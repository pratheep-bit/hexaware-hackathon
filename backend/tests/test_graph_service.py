import pytest
import networkx as nx
from app.services.graph_service import graph_service

def test_graph_initialization():
    """Verify seed nodes and edges exist in NetworkX graph"""
    assert graph_service.G.number_of_nodes() >= 6
    assert graph_service.G.number_of_edges() >= 4

def test_multi_hop_path_analysis():
    """Verify victim to sink multi-hop detection"""
    ctx = graph_service.analyze_graph_context("VICTIM_RAJESH_01", "MULE_LAYER1_001")
    assert ctx["is_sink_path"] is True
    assert ctx["hop_depth"] >= 2
    assert ctx["proximity_score"] > 0.70

def test_node_freeze_lifecycle():
    """Verify node can be frozen and unfrozen properly"""
    node = "MULE_LAYER2_002"
    
    # Freeze
    ok_f, msg_f = graph_service.freeze_node(node)
    assert ok_f is True
    assert graph_service.is_node_frozen(node) is True

    # Unfreeze
    ok_u, msg_u = graph_service.unfreeze_node(node)
    assert ok_u is True
    assert graph_service.is_node_frozen(node) is False

def test_record_transaction_updates_graph():
    """Verify recording transaction adds node and edge"""
    sender = "test_user_alpha@oksbi"
    receiver = "test_user_beta@okhdfc"
    
    graph_service.record_transaction(
        sender_id=sender,
        receiver_id=receiver,
        amount=1500.0,
        timestamp_str="2026-08-21T12:00:00Z",
        decision="ALLOW",
        risk=0.12
    )

    assert graph_service.G.has_node(sender)
    assert graph_service.G.has_node(receiver)
    assert graph_service.G.has_edge(sender, receiver)
