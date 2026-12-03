# tests/test_stage1_story.py
from src.stages.stage1_story import infer_causal_narrative, generate_story, run_stage1


def test_infer_causal_narrative_returns_string(mocker):
    mocker.patch(
        "src.stages.stage1_story.generate_text",
        return_value="They went to the beach first, then had lunch.",
    )
    result = infer_causal_narrative(
        descriptions={"p1.jpg": "beach scene", "p2.jpg": "restaurant"},
        context="beach holiday",
        model_name="gemini-2.5-flash",
    )
    assert isinstance(result, str)
    assert len(result) > 0


def test_infer_causal_narrative_prompt_forbids_reordering_scenes(mocker):
    """The arc feeds the page-by-page story, so an arc that moves a scene (the
    real CUFED run's "fireworks as the grand finale") drags the story with it."""
    mock_generate = mocker.patch(
        "src.stages.stage1_story.generate_text", return_value="An arc."
    )

    infer_causal_narrative(
        descriptions={"p1.jpg": "fireworks over a castle", "p2.jpg": "a rocket ride"},
        context="theme park",
        model_name="gemini-2.5-flash",
    )

    prompt = mock_generate.call_args[0][0]
    assert "do not reorder" in prompt


def test_generate_story_returns_k_pages(mocker):
    mocker.patch(
        "src.stages.stage1_story.generate_text",
        return_value='["Once upon a time.", "They played all day.", "Finally they went home."]',
    )

    result = generate_story(
        descriptions={"p1.jpg": "beach", "p2.jpg": "hotel", "p3.jpg": "food"},
        narrative="Fun trip narrative.",
        context="holiday",
        style="ghibli",
        language="en",
        model_name="gemini-2.5-flash",
    )
    assert len(result) == 3
    assert all(isinstance(p, str) for p in result)


def test_generate_story_strips_markdown_code_fence(mocker):
    """LLM often wraps the JSON array in ```json ... ``` fences; parser must unwrap it."""
    mocker.patch(
        "src.stages.stage1_story.generate_text",
        return_value=(
            "**Page text:**\n"
            "```json\n"
            '["Once upon a time.", "They played all day.", "Finally they went home."]\n'
            "```"
        ),
    )

    result = generate_story(
        descriptions={"p1.jpg": "a", "p2.jpg": "b", "p3.jpg": "c"},
        narrative="arc",
        context="ctx",
        style="ghibli",
        language="en",
        model_name="gemini-2.5-flash",
    )
    assert result == [
        "Once upon a time.",
        "They played all day.",
        "Finally they went home.",
    ]


def test_generate_story_fallback_on_bad_json(mocker):
    """If LLM returns invalid JSON, fall back to line splitting."""
    mocker.patch(
        "src.stages.stage1_story.generate_text",
        return_value="Page one text.\nPage two text.\nPage three text.",
    )

    result = generate_story(
        descriptions={"p1.jpg": "a", "p2.jpg": "b", "p3.jpg": "c"},
        narrative="arc",
        context="ctx",
        style="anime",
        language="zh-tw",
        model_name="gemini-2.5-flash",
    )
    assert len(result) == 3


def test_run_stage1_with_causal_inference(mocker):
    stage0_result = {
        "ordered_paths": ["p1.jpg", "p2.jpg", "p3.jpg"],
        "descriptions": {"p1.jpg": "beach", "p2.jpg": "hotel", "p3.jpg": "food"},
    }
    mock_narrative = mocker.patch(
        "src.stages.stage1_story.infer_causal_narrative", return_value="They had a great trip."
    )
    mock_story = mocker.patch(
        "src.stages.stage1_story.generate_story",
        return_value=["Page 1.", "Page 2.", "Page 3."],
    )
    config = {"model": "gemini-2.5-flash", "context_mode": "full", "use_causal_inference": True}

    result = run_stage1(
        stage0_result, context="beach holiday", style="ghibli", language="en", config=config
    )

    assert result["pages"] == ["Page 1.", "Page 2.", "Page 3."]
    assert result["narrative"] == "They had a great trip."
    mock_narrative.assert_called_once()
    mock_story.assert_called_once()


def test_run_stage1_without_causal_inference(mocker):
    stage0_result = {
        "ordered_paths": ["p1.jpg", "p2.jpg"],
        "descriptions": {"p1.jpg": "beach", "p2.jpg": "hotel"},
    }
    mock_narrative = mocker.patch("src.stages.stage1_story.infer_causal_narrative")
    mock_story = mocker.patch(
        "src.stages.stage1_story.generate_story", return_value=["Page 1.", "Page 2."]
    )
    config = {"model": "gemini-2.5-flash", "context_mode": "full", "use_causal_inference": False}

    result = run_stage1(
        stage0_result, context="trip", style="anime", language="zh-tw", config=config
    )

    assert result["narrative"] == ""
    mock_narrative.assert_not_called()
    mock_story.assert_called_once()


def test_generate_story_prompt_mentions_continuity_techniques(mocker):
    mock_generate = mocker.patch(
        "src.stages.stage1_story.generate_text",
        return_value='["A.", "B.", "C."]',
    )

    generate_story(
        descriptions={"p1.jpg": "a", "p2.jpg": "b", "p3.jpg": "c"},
        narrative="arc",
        context="ctx",
        style="ghibli",
        language="en",
        model_name="gemini-2.5-flash",
    )

    prompt = mock_generate.call_args[0][0]
    assert "recurring character" in prompt
    assert "consequence" in prompt


def test_generate_story_prompt_requires_grammatical_completeness(mocker):
    """Guards against telegraphic output (e.g. dropping 在/著/地 in Chinese)
    at any reading level, not just "simple" -- confirmed against a real
    generated page ("日本街頭走，開心一整天。") that read as a noun-string
    rather than a sentence."""
    mock_generate = mocker.patch(
        "src.stages.stage1_story.generate_text",
        return_value='["A."]',
    )

    generate_story(
        descriptions={"p1.jpg": "a"},
        narrative="arc",
        context="ctx",
        style="ghibli",
        language="zh-tw",
        model_name="gemini-2.5-flash",
        reading_level="simple",
    )

    prompt = mock_generate.call_args[0][0]
    assert "grammatically complete" in prompt


def test_generate_story_prompt_forbids_untranslated_words(mocker):
    """A real zh-tw page came back as 「像雲朵一樣 fluffy 的小羊」: the language rule
    held for the sentence but let one English adjective through."""
    mock_generate = mocker.patch(
        "src.stages.stage1_story.generate_text",
        return_value='["A."]',
    )

    generate_story(
        descriptions={"p1.jpg": "a"},
        narrative="arc",
        context="ctx",
        style="ghibli",
        language="zh-tw",
        model_name="gemini-2.5-flash",
        reading_level="standard",
    )

    prompt = mock_generate.call_args[0][0]
    assert "no word may be left in another language" in prompt


def test_generate_story_prompt_pins_each_page_to_its_photo(mocker):
    """Each page is illustrated from its own photo, so the story must not move
    scenes around -- confirmed against a real CUFED run where the LLM moved the
    fireworks page from first to last while the illustrations stayed put."""
    mock_generate = mocker.patch(
        "src.stages.stage1_story.generate_text",
        return_value='["A.", "B."]',
    )

    generate_story(
        descriptions={"p1.jpg": "fireworks over a castle", "p2.jpg": "a rocket ride"},
        narrative="arc",
        context="ctx",
        style="ghibli",
        language="en",
        model_name="gemini-2.5-flash",
    )

    prompt = mock_generate.call_args[0][0]
    assert "Page N must tell the scene of photo N" in prompt


def test_run_stage1_returns_language_used(mocker):
    stage0_result = {
        "ordered_paths": ["p1.jpg", "p2.jpg"],
        "descriptions": {"p1.jpg": "beach", "p2.jpg": "hotel"},
    }
    mocker.patch(
        "src.stages.stage1_story.generate_story", return_value=["Page 1.", "Page 2."]
    )
    config = {"model": "gemini-2.5-flash", "context_mode": "full", "use_causal_inference": False}

    result = run_stage1(
        stage0_result, context="trip", style="ghibli", language="zh-tw", config=config
    )

    assert result["language"] == "zh-tw"
