import math


def merge_without_skip(
    list1: list[int], list2: list[int]
) -> tuple[list[int], int, list[str]]:
    result: list[int] = []
    i = 0
    j = 0
    comparisons = 0
    trace: list[str] = []

    while i < len(list1) and j < len(list2):
        comparisons += 1
        if list1[i] == list2[j]:
            trace.append(
                f"Compare list1[{i}]={list1[i]} == list2[{j}]={list2[j]} -> Match! Advance both."
            )
            result.append(list1[i])
            i += 1
            j += 1
        elif list1[i] < list2[j]:
            trace.append(
                f"Compare list1[{i}]={list1[i]} < list2[{j}]={list2[j]} -> Advance i to {i + 1}."
            )
            i += 1
        else:
            trace.append(
                f"Compare list1[{i}]={list1[i]} > list2[{j}]={list2[j]} -> Advance j to {j + 1}."
            )
            j += 1

    return result, comparisons, trace


def merge_with_skip(
    list1: list[int], list2: list[int]
) -> tuple[list[int], int, int, int, list[str]]:
    result: list[int] = []
    i = 0
    j = 0
    comparisons = 0
    trace: list[str] = []

    skip1 = int(math.sqrt(len(list1)))
    skip2 = int(math.sqrt(len(list2)))

    if skip1 < 2:
        skip1 = 0
    if skip2 < 2:
        skip2 = 0

    while i < len(list1) and j < len(list2):
        comparisons += 1

        if list1[i] == list2[j]:
            trace.append(
                f"Compare list1[{i}]={list1[i]} == list2[{j}]={list2[j]} -> Match! Advance both."
            )
            result.append(list1[i])
            i += 1
            j += 1

        elif list1[i] < list2[j]:
            if skip1 > 0 and i % skip1 == 0 and i + skip1 < len(list1):
                comparisons += 1
                if list1[i + skip1] <= list2[j]:
                    trace.append(
                        f"list1[{i}]={list1[i]} < list2[{j}]={list2[j]} & skip check list1[{i + skip1}]={list1[i + skip1]} <= {list2[j]} -> SKIP i from {i} to {i + skip1}!"
                    )
                    i += skip1
                else:
                    trace.append(
                        f"list1[{i}]={list1[i]} < list2[{j}]={list2[j]} & skip check list1[{i + skip1}]={list1[i + skip1]} > {list2[j]} -> Normal step i to {i + 1}."
                    )
                    i += 1
            else:
                trace.append(
                    f"Compare list1[{i}]={list1[i]} < list2[{j}]={list2[j]} -> Advance i to {i + 1}."
                )
                i += 1

        else:
            if skip2 > 0 and j % skip2 == 0 and j + skip2 < len(list2):
                comparisons += 1
                if list2[j + skip2] <= list1[i]:
                    trace.append(
                        f"list1[{i}]={list1[i]} > list2[{j}]={list2[j]} & skip check list2[{j + skip2}]={list2[j + skip2]} <= {list1[i]} -> SKIP j from {j} to {j + skip2}!"
                    )
                    j += skip2
                else:
                    trace.append(
                        f"list1[{i}]={list1[i]} > list2[{j}]={list2[j]} & skip check list2[{j + skip2}]={list2[j + skip2]} > {list1[i]} -> Normal step j to {j + 1}."
                    )
                    j += 1
            else:
                trace.append(
                    f"Compare list1[{i}]={list1[i]} > list2[{j}]={list2[j]} -> Advance j to {j + 1}."
                )
                j += 1

    return result, comparisons, skip1, skip2, trace