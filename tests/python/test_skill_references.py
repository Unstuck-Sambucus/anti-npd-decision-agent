from pathlib import Path


def test_skill_references_exist_and_are_linked():
    skill = Path("skills/anti-npd-agent/SKILL.md").read_text()
    for name in ("personas.md", "observer-note-rubric.md", "privacy-and-evidence.md"):
        assert name in skill
        assert (Path("skills/anti-npd-agent/references") / name).exists()


def test_persona_reference_contains_every_public_persona():
    text = Path("skills/anti-npd-agent/references/personas.md").read_text()
    for persona in ("心理师", "破碎者", "以毒攻毒", "工作牛马", "暴怒者", "理想女儿", "非情绪性日常"):
        assert persona in text
