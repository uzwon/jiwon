import streamlit as st
import base64
from html import escape
from pathlib import Path

FOLDER = Path(__file__).parent  # main.py가 있는 폴더
MAX_COUNT = 100  # 입력할 수 있는 최대 분자 수 = 물질마다 그리는 최대 그림 수

def read_reactions():
    """reactions.txt를 읽어 [이름, 반응식, 종류, 설명] 목록을 만든다.
    파일이 없거나 쓸 반응이 없으면 기본 반응 2개를 쓴다. (예외 처리)"""
    default_reactions = [
        ["물 생성", "2H2 + O2 -> 2H2O", "합성", "수소와 산소가 반응하여 물이 만들어집니다."],
        ["암모니아 합성", "N2 + 3H2 -> 2NH3", "합성", "질소와 수소가 반응하여 암모니아가 만들어집니다."],
    ]
    try:
        file = open(FOLDER / "reactions.txt", "r", encoding="utf-8")
    except FileNotFoundError:
        st.warning("reactions.txt 파일이 없어 기본 반응 2개로 실행합니다.")
        return default_reactions

    reactions = []
    line_number = 0
    for line in file:
        line_number += 1  # 빈 줄도 세야 실제 줄 번호와 맞는다.
        line = line.strip()
        if line == "":
            continue  # 빈 줄은 건너뛴다.
        reaction = line.split(",")
        if len(reaction) != 4:
            st.warning(f"{line_number}번째 줄을 건너뛰었습니다: 항목은 4개여야 합니다.")
        elif "->" not in reaction[1]:
            st.warning(f"{line_number}번째 줄을 건너뛰었습니다: 반응식에 ->가 필요합니다")
        else:
            reactions.append(reaction)
    file.close()

    if len(reactions) == 0:
        st.warning("사용 가능한 반응이 없어 기본 반응 2개로 실행합니다.")
        return default_reactions
    return reactions


def parse_reaction(equation):
    """반응식을 ->와 +로 쪼개 [반응물 목록, 생성물 목록]을 만든다. 물질 하나는 [화학식, 계수].
    '2H2 + O2 -> 2H2O' → [[['H2', 2], ['O2', 1]], [['H2O', 2]]]"""
    result = []
    for side in equation.split("->"):  # 화살표 왼쪽은 반응물, 오른쪽은 생성물
        substances = []
        for text in side.split("+"):  # + 로 나눠 물질 하나씩
            text = text.strip()
            position = 0
            while position < len(text) and text[position].isdigit():
                position += 1  # 맨 앞 숫자(계수)가 어디까지인지 찾는다.
            if position == 0:
                coefficient = 1  # 앞에 숫자가 없으면 계수는 1
            else:
                coefficient = int(text[:position])
            substances.append([text[position:], coefficient])  # 숫자 뒤가 화학식
        result.append(substances)
    return result


def calculate(reactants, products, counts):
    """반응 횟수(steps)와, 반응 전 개수(before)·1번당 변화량(changes) 목록을 구한다."""
    possible = []
    for i in range(len(reactants)):
        possible.append(counts[i] // reactants[i][1])  # 이 반응물로 반응할 수 있는 횟수
    steps = min(possible)  # 가장 적은 횟수에서 멈춘다. (한계 반응물)

    before = counts.copy()
    changes = []
    for formula, coefficient in reactants:
        changes.append(-coefficient)  # 반응물은 1번에 계수만큼 줄고
    for formula, coefficient in products:
        before.append(0)
        changes.append(coefficient)  # 생성물은 0개에서 1번에 계수만큼 는다.
    return steps, before, changes


def counts_at_step(before, changes, step):
    """step번 반응한 뒤의 개수 목록: 처음 개수 + 변화량 × step"""
    counts = []
    for i in range(len(before)):
        counts.append(before[i] + changes[i] * step)
    return counts


def display_formula(formula):
    # 화면에서만 H2O를 H₂O처럼 표시합니다.
    digits = "0123456789"
    subscripts = "₀₁₂₃₄₅₆₇₈₉"
    result = ""
    for letter in formula:
        if letter in digits:
            result += subscripts[int(letter)]
        else:
            result += letter
    return result


def show_history_table(substances, before, changes, steps):
    table = "| 단계 |"
    for substance in substances:
        table += substance[0] + "|"
    table += "\n" + "| --- " * (1 + len(substances)) + "|\n"
    first = 0
    if steps >= 100:
        page = st.number_input("단계 표 페이지", 1, steps // 100 + 1)
        first = (page - 1) * 100
    last_step = min(first + 99, steps)
    for step in range(first, last_step + 1):
        table += f"| {step} |"
        for count in counts_at_step(before, changes, step):
            table += f" {count} |"
        table += "\n"
    st.markdown(table)


def show_molecules(substances, before, after):
    # 개수가 많을 때도 한 그림이 한 분자를 나타내도록 페이지를 나눕니다.
    start = 0
    largest = max(before + after)
    if largest > 100:
        page = st.number_input("물질별 모형 페이지 (100개씩)", 1, (largest + 99) // 100)
        start = (page - 1) * 100
    panel = '<div class="molecule-comparison"><h3>반응 전</h3><h3>반응 후</h3>'
    for i in range(len(substances)):
        formula = substances[i][0]
        path = Path(__file__).with_name("molecules") / (formula + ".svg")
        # SVG 파일 내용을 HTML 이미지에 넣을 수 있는 문자열로 바꿉니다.
        image_bytes = path.read_bytes()
        data = base64.b64encode(image_bytes).decode("ascii")
        icon = f'<img src="data:image/svg+xml;base64,{data}" alt="">'
        for count in (before[i], after[i]):
            visible = count - start
            if visible < 0:
                visible = 0
            elif visible > 100:
                visible = 100
            panel += f'<div class="species"><b>{escape(formula)} · {count}개</b>'
            panel += '<div class="particles">' + icon * visible + '</div></div>'
    st.html(panel + '</div>')


def show_change_table(reactants, products, initial, final):
    st.subheader("반응 전후 분자 수")
    header = "| 분자 수(개) |"
    divider = "| --- |"
    before = "| 반응 전 |"
    change = "| 변화량 |"
    after = "| **반응 후** |"

    substances = reactants + products
    for i in range(len(substances)):
        formula = display_formula(substances[i][0])
        first = initial[i]
        last = final[i]
        difference = last - first
        sign = ""
        if difference > 0:
            sign = "+"
        header += f" {formula} |"
        divider += " ---: |"
        before += f" {first} |"
        change += f" {sign}{difference} |"
        after += f" **{last}** |"

    with st.container(key="reaction-summary"):
        st.markdown("\n".join([header, divider, before, change, after]))


def show_result(reactants, products, final):
    amounts = []
    for i in range(len(products)):
        formula = products[i][0]
        # 최종 개수 목록에는 반응물 다음에 생성물이 들어 있습니다.
        count = final[len(reactants) + i]
        amounts.append(f"{formula} {count}개")
    st.html('<h2 class="reaction-result">최대 생성량 · ' + escape(", ".join(amounts)) + '</h2>')
    remaining = []
    for i in range(len(reactants)):
        formula = reactants[i][0]
        remaining.append(f"{formula} {final[i]}개")
    st.write("남은 반응물 · " + ", ".join(remaining))


def show_screen():
    st.set_page_config(page_title="화학 반응 시뮬레이터", layout="centered")
    css = Path(__file__).with_name("style.css").read_text(encoding="utf-8")
    st.html("<style>" + css + "</style>")
    st.title("화학 반응 시뮬레이터")

    # 파일에서 읽은 반응의 이름만 모아 선택 메뉴에 사용합니다.
    reactions = read_reactions()
    reaction_names = []

    for reaction in reactions:
        reaction_names.append(reaction[0])

    # 선택한 이름의 위치를 찾아 그 반응의 전체 정보를 꺼냅니다.
    selected_name = st.selectbox("반응 선택", reaction_names, key="selected_name")
    selected_index = reaction_names.index(selected_name)
    selected_reaction = reactions[selected_index]

    # 반응식을 해석하여 반응물 및 생성물 목록을 만듭니다.
    equation = selected_reaction[1]
    parsed_reaction = parse_reaction(equation)
    reactants = parsed_reaction[0]
    products = parsed_reaction[1]

    # 파일에 저장된 반응식, 종류, 설명을 표시합니다.
    sides = []
    for side in parsed_reaction:
        terms = []
        for formula, coefficient in side:
            term = display_formula(formula)
            if coefficient != 1:
                term = str(coefficient) + term
            terms.append(term)
        sides.append(" + ".join(terms))
    st.html('<h2 class="reaction-equation">' + escape(" → ".join(sides)) + '</h2>')
    details = []
    for text in selected_reaction[2:]:
        if text != "":
            details.append(text)
    st.caption(" · ".join(details))

    reactant_counts = []
    for i in range(len(reactants)):
        if i % 2 == 0:
            columns = st.columns(2)
        formula = reactants[i][0]
        # 최솟값과 처음 값은 0이며 증감 버튼은 1개씩 바꿉니다.
        count = columns[i % 2].number_input(
            formula + " 분자 수",
            min_value=0,
            value=0,
            step=1
        )
        reactant_counts.append(count)

    steps, before, changes = calculate(reactants, products, reactant_counts)
    after = counts_at_step(before, changes, steps)

    show_result(reactants, products, after)
    note = "주어진 반응식의 정반응만 고려한 이론적 최대량입니다."
    if selected_name == "암모니아 합성":
        note += " 실제 암모니아 평형 수율은 온도와 압력에 따라 달라집니다."
    st.caption(note)
    show_molecules(reactants + products, before, after)
    show_change_table(reactants, products, before, after)
    with st.expander("단계별 수치 보기"):
        show_history_table(reactants + products, before, changes, steps)


show_screen()
