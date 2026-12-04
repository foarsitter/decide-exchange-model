from unittest import TestCase

from decide.model import base


class TestActorIssue(TestCase):
    def test_determine_position(self) -> None:
        position = 50
        salience = 0.25
        power = 0.10

        actor = base.Actor("Test")
        issue = base.Issue("Test")

        actor_issue = base.ActorIssue(
            actor=actor,
            issue=issue,
            position=position,
            power=power,
            salience=salience,
        )

        assert actor_issue.power == power
        assert actor_issue.salience == salience
        assert actor_issue.position == position

        assert actor_issue.is_left_to_nbs(51), position
