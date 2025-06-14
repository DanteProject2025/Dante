import pytest

from reflection.reflection import (_parse_attitude_context,
                                   _parse_emotion_context,
                                   _parse_motivation_events,
                                   _parse_personality_context)


def test_parse_personality_context_reinforcement_and_situation():
    text = (
        "Reinforcement: type=positive,source=internal,magnitude=0.75 "
        "Situation: stress=0.85, social_pressure=0.40"
    )
    ctx = _parse_personality_context(text)
    assert "reinforcement_event" in ctx
    assert ctx["reinforcement_event"] == {
        "type": "positive",
        "source": "internal",
        "magnitude": 0.75,
    }
    assert ctx["situation_data"] == {"stress": 0.85, "social_pressure": 0.40}


def test_parse_motivation_events_all_fields():
    text = (
        "motivation:instincts:food=0.9,shelter=0.1 "
        "motivation:drive:hunger=0.8,thirst=0.6 "
        "motivation:arousal:stress=0.7,boredom=0.2 "
        "motivation:needs:physiological=0.5,safety=0.4 "
        "motivation:expectancy:goalA=0.6;goalB=0.3 "
        "motivation:value:goalA=0.7;goalB=0.4 "
        "motivation:sd:autonomy=0.2,competence=0.8,relatedness=0.5"
    )
    events = _parse_motivation_events(text)
    assert events["instincts"] == {"food": 0.9, "shelter": 0.1}
    assert events["drive_signals"] == {"hunger": 0.8, "thirst": 0.6}
    assert events["arousal_data"] == {"stress": 0.7, "boredom": 0.2}
    assert events["needs_feedback"] == {"physiological": 0.5, "safety": 0.4}
    assert "expectancy" in events and "goalA" in events["expectancy"]
    assert events["expectancy"]["goalA"]["expectancy"] == 0.6
    assert events["expectancy"]["goalA"]["value"] == 0.7
    assert events["sd_inputs"] == {
        "autonomy": 0.2,
        "competence": 0.8,
        "relatedness": 0.5,
    }


def test_parse_attitude_context_various():
    text = (
        "behavior:role_playing,topic=eco,strength=0.5 "
        "behavior:public_declaration,topic=tech,strength=0.3 "
        "social_influence:0.2 "
        "pattern:eco=3,tech=1 "
        "specific_attitude:eco=0.8 "
        "self_reflection_boost:0.1"
    )
    ctx = _parse_attitude_context(text)
    assert len(ctx["behavior_events"]) == 2
    assert ctx["behavior_events"][0]["process"] == "role_playing"
    assert ctx["social_influence"] == 0.2
    assert ctx["pattern_observation"]["eco"] == 3.0
    assert ctx["specific_attitudes"]["eco"] == 0.8
    assert ctx["self_reflection_boost"] == 0.1


def test_parse_emotion_context_all():
    text = (
        "Physio: heart_rate=100,skin_conductance=5,hormone_level=50 "
        "Emo_behavior:smile,frown "
        "Cognitive:perceived_threat,recalled_memory"
    )
    ctx = _parse_emotion_context(text)
    assert ctx["physio"] == {
        "heart_rate": 100.0,
        "skin_conductance": 5.0,
        "hormone_level": 50.0,
    }
    assert ctx["behavior"] == ["smile", "frown"]
    assert "perceived_threat" in ctx["cognitive"]


if __name__ == "__main__":
    pytest.main()
