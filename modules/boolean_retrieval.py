import re
from modules.preprocessing import preprocess_text


def boolean_and(list1: list[int], list2: list[int]) -> list[int]:
    result: list[int] = []
    i, j = 0, 0
    while i < len(list1) and j < len(list2):
        if list1[i] == list2[j]:
            result.append(list1[i])
            i += 1
            j += 1
        elif list1[i] < list2[j]:
            i += 1
        else:
            j += 1
    return result


def boolean_or(list1: list[int], list2: list[int]) -> list[int]:
    result: list[int] = []
    i, j = 0, 0
    while i < len(list1) and j < len(list2):
        if list1[i] == list2[j]:
            result.append(list1[i])
            i += 1
            j += 1
        elif list1[i] < list2[j]:
            result.append(list1[i])
            i += 1
        else:
            result.append(list2[j])
            j += 1
    result.extend(list1[i:])
    result.extend(list2[j:])
    return result


def boolean_not(posting_list: list[int], all_doc_ids: list[int]) -> list[int]:
    excluded = set(posting_list)
    return [doc_id for doc_id in all_doc_ids if doc_id not in excluded]


def _tokenize_boolean_query(query: str) -> list[str]:
    raw_tokens = re.findall(r"\(|\)|\b\w+\b", query)
    tokens: list[str] = []
    operators = {"AND", "OR", "NOT"}

    for tok in raw_tokens:
        upper_tok = tok.upper()
        if upper_tok in operators or tok in {"(", ")"}:
            # إضافة AND ضمني إذا جاءت كلمتان متتاليتان بدون معامل بينهما
            if (
                tokens
                and tokens[-1] not in {"AND", "OR", "NOT", "("}
                and upper_tok in {"NOT", "("}
            ):
                tokens.append("AND")
            tokens.append(upper_tok if upper_tok in operators else tok)
        else:
            if tokens and tokens[-1] not in {"AND", "OR", "NOT", "("}:
                tokens.append("AND")
            tokens.append(tok)

    return tokens


def _to_postfix(tokens: list[str]) -> list[str]:
    precedence = {"NOT": 3, "AND": 2, "OR": 1}
    output: list[str] = []
    stack: list[str] = []

    for token in tokens:
        if token == "(":
            stack.append(token)
        elif token == ")":
            while stack and stack[-1] != "(":
                output.append(stack.pop())
            if not stack:
                raise ValueError("Mismatched parentheses in query.")
            stack.pop()
        elif token in precedence:
            while (
                stack
                and stack[-1] != "("
                and (
                    precedence[stack[-1]] > precedence[token]
                    or (
                        precedence[stack[-1]] == precedence[token]
                        and token != "NOT"
                    )
                )
            ):
                output.append(stack.pop())
            stack.append(token)
        else:
            output.append(token)

    while stack:
        top = stack.pop()
        if top in {"(", ")"}:
            raise ValueError("Mismatched parentheses in query.")
        output.append(top)

    return output


def execute_boolean_query(
    query: str,
    inverted_index: dict[str, list[int]],
    all_doc_ids: list[int],
    use_stemming: bool = True,
) -> dict[str, object]:
    """
    تنفيذ Boolean Query وإرجاع النتيجة النهائية + خطوات التنفيذ بالتفصيل.
    """
    steps: list[dict[str, object]] = []
    tokens = _tokenize_boolean_query(query)

    if not tokens:
        return {"results": [], "steps": steps, "error": "Empty query."}

    try:
        postfix = _to_postfix(tokens)
    except ValueError as exc:
        return {"results": [], "steps": steps, "error": str(exc)}

    eval_stack: list[tuple[str, list[int]]] = []

    for token in postfix:
        if token == "NOT":
            if not eval_stack:
                return {"results": [], "steps": steps, "error": "Invalid NOT usage."}
            label, operand = eval_stack.pop()
            res = boolean_not(operand, all_doc_ids)
            expr = f"NOT ({label})"
            steps.append(
                {
                    "operation": expr,
                    "input_1": operand,
                    "input_2": None,
                    "output": res,
                }
            )
            eval_stack.append((expr, res))

        elif token in {"AND", "OR"}:
            if len(eval_stack) < 2:
                return {
                    "results": [],
                    "steps": steps,
                    "error": f"Invalid {token} operator usage.",
                }
            label2, right = eval_stack.pop()
            label1, left = eval_stack.pop()
            res = boolean_and(left, right) if token == "AND" else boolean_or(left, right)
            expr = f"({label1} {token} {label2})"
            steps.append(
                {
                    "operation": expr,
                    "input_1": left,
                    "input_2": right,
                    "output": res,
                }
            )
            eval_stack.append((expr, res))

        else:
            processed_terms = preprocess_text(token, use_stemming=use_stemming)
            if not processed_terms:
                postings = list(all_doc_ids)
                term_label = f"{token} [stop-word -> ALL]"
            else:
                stemmed_term = processed_terms[0]
                postings = inverted_index.get(stemmed_term, [])
                term_label = f"{token} -> '{stemmed_term}'"

            steps.append(
                {
                    "operation": f"Fetch postings for {term_label}",
                    "input_1": None,
                    "input_2": None,
                    "output": postings,
                }
            )
            eval_stack.append((term_label, postings))

    if len(eval_stack) != 1:
        return {"results": [], "steps": steps, "error": "Malformed boolean query."}

    return {
        "results": eval_stack[0][1],
        "steps": steps,
        "error": None,
    }