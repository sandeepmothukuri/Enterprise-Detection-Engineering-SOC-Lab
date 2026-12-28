import unittest
from unittest.mock import AsyncMock, patch

from websockets.exceptions import ConnectionClosed

import streamer


class StreamTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        streamer.CLIENTS.clear()
        self.addCleanup(streamer.CLIENTS.clear)

    async def test_empty(self):
        await streamer.broadcast("alert")

    async def test_delivery(self):
        client = AsyncMock()
        streamer.CLIENTS.add(client)
        await streamer.broadcast("alert")
        client.send.assert_awaited_once_with("alert")
        self.assertEqual(streamer.CLIENTS, {client})

    async def test_remove_only_closed_clients(self):
        live, closed = AsyncMock(), AsyncMock()
        closed.send.side_effect = ConnectionClosed(None, None)
        streamer.CLIENTS.update([live, closed])
        await streamer.broadcast("alert")
        live.send.assert_awaited_once_with("alert")
        self.assertEqual(streamer.CLIENTS, {live})

    @patch.dict("os.environ", OPENSEARCH_CA_CERT="/app/root-ca.pem")
    @patch("streamer.OpenSearch")
    def test_verified_tls(self, constructor):
        streamer.get_os_client()
        options = constructor.call_args.kwargs
        self.assertTrue(options["use_ssl"])
        self.assertTrue(options["verify_certs"])
        self.assertEqual(options["ca_certs"], "/app/root-ca.pem")
