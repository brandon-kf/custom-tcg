"""E2E: Fire Dancer crafts a Torch from held Stick and Cloth.

Flow overview:
- Turn 1 (P1): Draw and play Stick, Fire Dancer holds it.
- Turn 3 (P1): Draw and play Cloth, Fire Dancer holds it.
- Turn 5 (P1): Play Fire Dancer.
- Turn 7 (P1): Activate Fire Dancer to craft torch; verify Torch is created
  and held by the Fire Dancer.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from custom_tcg.common.action.hold import Hold
from custom_tcg.common.being.fire_dancer import FireDancer
from custom_tcg.common.item.cloth import Cloth
from custom_tcg.common.item.stick import Stick
from custom_tcg.common.item.torch import Torch
from custom_tcg.common.util.e2e_test_beings import activate_fire_dancer
from custom_tcg.core.util.e2e_test import (
    choose_by_name_contains,
    end_current_process,
    play_card,
)

if TYPE_CHECKING:
    from custom_tcg.core.game import Game


def test_game_e2e_torch_recipe(game: Game) -> None:
    """End-to-end: Fire Dancer crafts Torch from Stick and Cloth."""
    g = game

    # Setup deck: Direct approach with materials and Fire Dancer
    # Deck order: Draw pops last-first, so append in reverse desired draw order.
    # We want to draw Stick, Cloth, then Fire Dancer.
    game.players[0].main_cards.extend(
        (
            FireDancer.create(player=game.players[0]),
            Cloth.create(player=game.players[0]),
            Stick.create(player=game.players[0]),
        ),
    )

    game.setup()

    choices = g.start()
    assert choices, "Expected initial choices from first process activation"

    # Turn 1 (P1): Draw and play Stick
    choose_by_name_contains(
        g,
        "Activate from card 'Peasant' action(s): 'Draw 1 card'",
    )
    play_card(g, "Stick")
    end_current_process(g)  # End Play
    end_current_process(g)  # End Rest

    # Turn 2 (P2): no-op
    end_current_process(g)
    end_current_process(g)

    # Turn 3 (P1): Draw and play Cloth
    choose_by_name_contains(
        g,
        "Activate from card 'Peasant' action(s): 'Draw 1 card'",
    )
    play_card(g, "Cloth")
    end_current_process(g)
    end_current_process(g)

    # Turn 4 (P2): no-op
    end_current_process(g)
    end_current_process(g)

    # Turn 5 (P1): Play Fire Dancer
    choose_by_name_contains(
        g,
        "Activate from card 'Peasant' action(s): 'Draw 1 card'",
    )
    play_card(g, "Fire Dancer")

    # Get references to the played cards
    fire_dancer_cards = [
        c for c in g.context.player.played if isinstance(c, FireDancer)
    ]
    stick_cards = [c for c in g.context.player.played if isinstance(c, Stick)]
    cloth_cards = [c for c in g.context.player.played if isinstance(c, Cloth)]

    assert fire_dancer_cards, "Expected Fire Dancer to be in play"
    assert stick_cards, "Expected Stick to be in play"
    assert cloth_cards, "Expected Cloth to be in play"

    fire_dancer = fire_dancer_cards[0]
    stick = stick_cards[0]
    cloth = cloth_cards[0]

    # Programmatically execute Hold actions for Fire Dancer to hold the materials
    hold_stick = Hold(
        card_holding=fire_dancer,
        card_held=stick,
        card=fire_dancer,
        player=g.context.player,
    )
    hold_stick.enter(g.context)

    hold_cloth = Hold(
        card_holding=fire_dancer,
        card_held=cloth,
        card=fire_dancer,
        player=g.context.player,
    )
    hold_cloth.enter(g.context)

    end_current_process(g)
    end_current_process(g)

    # Turn 6 (P2): no-op
    end_current_process(g)
    end_current_process(g)

    # Verify materials are now held by Fire Dancer
    stick_held_effects = [
        e for e in stick.effects if hasattr(e, "card_holding")
    ]
    assert stick_held_effects, "Stick should be held"
    assert stick_held_effects[0].card_holding.name == "Fire Dancer", (
        "Stick should be held by Fire Dancer"
    )

    cloth_held_effects = [
        e for e in cloth.effects if hasattr(e, "card_holding")
    ]
    assert cloth_held_effects, "Cloth should be held"
    assert cloth_held_effects[0].card_holding.name == "Fire Dancer", (
        "Cloth should be held by Fire Dancer"
    )

    # Turn 7 (P1): Use Fire Dancer to craft torch
    activate_fire_dancer(g, craft_torch=True)

    # Verify torch was created and is held by Fire Dancer
    torch_cards = [c for c in g.context.player.played if isinstance(c, Torch)]
    assert torch_cards, "Expected a Torch to be created by Fire Dancer"

    torch = torch_cards[0]
    held_effects = [e for e in torch.effects if hasattr(e, "card_holding")]
    assert held_effects, "Torch should be held after creation"
    assert held_effects[0].card_holding.name == "Fire Dancer", (
        "Torch should be held by Fire Dancer"
    )

    # Verify materials were consumed (Stick and Cloth should be discarded)
    stick_cards = [c for c in g.context.player.played if isinstance(c, Stick)]
    assert not stick_cards, "Stick should be discarded during torch crafting"

    cloth_cards = [c for c in g.context.player.played if isinstance(c, Cloth)]
    assert not cloth_cards, "Cloth should be discarded during torch crafting"

    # Verify torch has expected stats
    item_stats = next(
        (e for e in torch.effects if hasattr(e, "heft")),
        None,
    )
    assert item_stats is not None, "Torch should have ItemStats effect"
    assert item_stats.heft == 1, "Torch should have heft of 1"
    assert item_stats.utility == 2, "Torch should have utility of 2"
    assert item_stats.uniquity == 1, "Torch should have uniquity of 1"

    # End Play + Rest for completeness
    end_current_process(g)
    end_current_process(g)
