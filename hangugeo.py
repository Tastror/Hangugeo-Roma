import json
import pathlib
import sys

start = (
    "ㄱ", "ㄲ", "ㄴ", "ㄷ", "ㄸ", "ㄹ", "ㅁ", "ㅂ", "ㅃ", "ㅅ",
    "ㅆ", "ㅇ", "ㅈ", "ㅉ", "ㅊ", "ㅋ", "ㅌ", "ㅍ", "ㅎ"
)
mid = (
    "ㅏ", "ㅐ", "ㅑ", "ㅒ", "ㅓ", "ㅔ", "ㅕ", "ㅖ", "ㅗ", "ㅘ",
    "ㅙ", "ㅚ", "ㅛ", "ㅜ", "ㅝ", "ㅞ", "ㅟ", "ㅠ", "ㅡ", "ㅢ",
    "ㅣ"
)
end = (
    " ", "ㄱ", "ㄲ", "ㄳ", "ㄴ", "ㄵ", "ㄶ", "ㄷ", "ㄹ", "ㄺ",
    "ㄻ", "ㄼ", "ㄽ", "ㄾ", "ㄿ", "ㅀ", "ㅁ", "ㅂ", "ㅄ", "ㅅ",
    "ㅆ", "ㅇ", "ㅈ", "ㅊ", "ㅋ", "ㅌ", "ㅍ", "ㅎ"
)


def divide(single_korean) -> dict:
    value = ord(single_korean)
    part_1 = (value - 44032) // 588
    part_2 = (value - 44032 - part_1 * 588) // 28
    part_3 = (value - 44032) % 28
    return {
        "org": single_korean,
        "res_str": start[part_1] + " " + mid[part_2] + " " + end[part_3],
        "res": [start[part_1], mid[part_2], end[part_3]],
        "value": [part_1, part_2, part_3],
    }


def _reading(rule, word_start):
    if isinstance(rule, list):
        return rule[0] if word_start else rule[1]
    return rule


def roma(korean, use_separate) -> dict:
    rules_path = pathlib.Path("hangugeo.json")
    if getattr(sys, "frozen", False):
        rules_path = pathlib.Path(sys.executable).with_name(rules_path.name)
    if not rules_path.is_file():
        rules_path = pathlib.Path(__file__).with_name(rules_path.name)
    with rules_path.open(encoding="utf-8") as rules_file:
        rules = json.load(rules_file)

    if isinstance(use_separate, str):
        separator = use_separate if use_separate in ("'", "-") else ""
    else:
        separator = "'" if use_separate else ""

    res = []
    word_start = True
    for char in korean:
        if "가" <= char <= "힣":
            initial, vowel, final = divide(char)["res"]
            onset = _reading(rules["start"][initial], word_start)
            sound = (
                onset
                + _reading(rules["mid"][vowel], word_start and not onset)
                + _reading(rules["end"][final], False)
            )
        elif char in start and char != "ㅇ":
            sound = _reading(rules["start"][char], word_start)
        elif char in mid:
            sound = _reading(rules["mid"][char], word_start)
        elif char in end and char != " ":
            sound = _reading(rules["end"][char], word_start)
        else:
            res.append(char)
            word_start = True
            continue
        if separator and not word_start:
            res.append(separator)
        res.append(sound)
        word_start = False
    return {
        "res_str": "".join(res),
        "res": res,
    }


if __name__ == "__main__":
    demo = pathlib.Path('demo')
    files = demo.glob("*.txt")
    deal_files = []
    for mem in files:
        if not str(mem).endswith("_out.txt"):
            deal_files.append(mem)
    for mem in deal_files:
        with mem.open("r", encoding="utf-8") as f:
            input_korean = f.read()
            output_korean = roma(input_korean, True)["res_str"]
        with (demo / (str(mem.stem) + "_out.txt")).open("w+", encoding="utf-8") as f:
            f.write(output_korean)

    input_korean = "이것은 무엇 입니까?"
    print(json.dumps(roma(input_korean, True), indent=4))
