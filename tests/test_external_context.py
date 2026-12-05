"""External research context (``--context``) reaches the initial agent state."""

from unittest.mock import MagicMock

from tradingagents.graph.propagation import Propagator
from tradingagents.graph.trading_graph import TradingAgentsGraph


class TestExternalContext:

    def test_context_prepended_to_initial_message(self):
        state = Propagator().create_initial_state("NVDA", "2026-01-10", context="Earnings beat")
        msg = state["messages"][0][1]
        assert msg.startswith("EXTERNAL RESEARCH CONTEXT")
        assert "Earnings beat" in msg
        assert msg.endswith("TICKER TO ANALYZE: NVDA")
        assert state["company_of_interest"] == "NVDA"

    def test_no_context_keeps_plain_ticker_message(self):
        state = Propagator().create_initial_state("NVDA", "2026-01-10")
        assert state["messages"] == [("human", "NVDA")]

    def test_context_and_past_context_are_independent(self):
        state = Propagator().create_initial_state(
            "NVDA", "2026-01-10", past_context="prior decision", context="news brief"
        )
        assert state["past_context"] == "prior decision"
        assert "news brief" in state["messages"][0][1]

    def test_propagate_forwards_context_to_run_graph(self):
        graph = MagicMock()
        graph.config = {"checkpoint_enabled": False}
        graph._checkpointer_ctx = None
        TradingAgentsGraph.propagate(graph, "NVDA", "2026-01-10", context="brief")
        graph._run_graph.assert_called_once_with("NVDA", "2026-01-10", context="brief")
