# Lesson Template Format

Each lesson template is a static JSON file stored by learning level.

## File Location
- `beginner/*.json`
- `elementary/*.json`
- `intermediate/*.json`

## Required Root Fields
- `template_id`
- `level`
- `topic`
- `title`
- `target_words`
- `activities`

## Activity Shape
Each item in `activities` should include:
- `activity_id`
- `type` (`listening`, `speaking`, `vocabulary`, `dialogue`)
- `prompt_text`

Optional fields:
- `expected_answer`
- `translation`
- `word`
- `hints`

## MVP Rule
Templates are authored JSON, not fully AI-generated lessons.
AI may later personalize around these templates, but the baseline lesson structure lives here.
