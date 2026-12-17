from time import perf_counter


def _normalize_target(target: str) -> str:
    return str(target).strip().casefold()


def linear_search(names: list[str], target: str) -> tuple[int, int, float]:
    """Return index, key comparisons, and search duration in milliseconds."""
    normalized_target = _normalize_target(target)
    comparisons = 0
    started = perf_counter()

    for index, name in enumerate(names):
        comparisons += 1
        if name == normalized_target:
            elapsed_ms = (perf_counter() - started) * 1000
            return index, comparisons, elapsed_ms

    elapsed_ms = (perf_counter() - started) * 1000
    return -1, comparisons, elapsed_ms


def binary_search(
    names: list[str], target: str, record_steps: bool = False
) -> tuple[int, int, float, list[dict[str, int | str]]]:
    """Search sorted names and optionally return the left/middle/right trace."""
    normalized_target = _normalize_target(target)
    left = 0
    right = len(names) - 1
    comparisons = 0
    trace: list[dict[str, int | str]] = []
    started = perf_counter()

    while left <= right:
        step_left = left
        step_right = right
        middle = (left + right) // 2
        checked_name = names[middle]
        comparisons += 1

        if checked_name == normalized_target:
            if record_steps:
                trace.append(
                    {
                        "Iterasi": len(trace) + 1,
                        "Indeks Kiri": step_left,
                        "Indeks Tengah": middle,
                        "Indeks Kanan": step_right,
                        "Nama Diperiksa": checked_name,
                        "Keputusan": "Ditemukan",
                    }
                )
            elapsed_ms = (perf_counter() - started) * 1000
            return middle, comparisons, elapsed_ms, trace

        comparisons += 1
        if checked_name < normalized_target:
            decision = "Cari bagian kanan"
            left = middle + 1
        else:
            decision = "Cari bagian kiri"
            right = middle - 1

        if record_steps:
            trace.append(
                {
                    "Iterasi": len(trace) + 1,
                    "Indeks Kiri": step_left,
                    "Indeks Tengah": middle,
                    "Indeks Kanan": step_right,
                    "Nama Diperiksa": checked_name,
                    "Keputusan": decision,
                }
            )

    elapsed_ms = (perf_counter() - started) * 1000
    return -1, comparisons, elapsed_ms, trace


def jump_search(
    names: list[str], target: str, record_steps: bool = False
) -> tuple[int, int, float, list[dict[str, int | str]]]:
    """Search sorted names using Jump Search."""
    normalized_target = _normalize_target(target)
    n = len(names)
    jump_size = int(n ** 0.5)

    previous = 0
    current = jump_size
    comparisons = 0
    trace: list[dict[str, int | str]] = []

    started = perf_counter()

    # Melakukan lompatan untuk menemukan blok
    while previous < n:
        block_end = min(current, n) - 1
        checked_name = names[block_end]

        comparisons += 1
        is_before_target = checked_name < normalized_target

        if record_steps:
            trace.append(
                {
                    "Iterasi": len(trace) + 1,
                    "Tahapan": "Lompatan",
                    "Indeks Diperiksa": block_end,
                    "Nama Diperiksa": checked_name,
                    "Keputusan": (
                        "Lanjut ke blok berikutnya"
                        if is_before_target
                        else "Blok ditemukan"
                    ),
                }
            )

        if not is_before_target:
            break

        previous = current
        current += jump_size

    # Melakukan pencarian berurutan dalam blok
    if previous < n:
        block_limit = min(current, n)

        while previous < block_limit:
            checked_name = names[previous]

            comparisons += 1

            if checked_name == normalized_target:
                if record_steps:
                    trace.append(
                        {
                            "Iterasi": len(trace) + 1,
                            "Tahapan": "Pencarian Berurutan",
                            "Indeks Diperiksa": previous,
                            "Nama Diperiksa": checked_name,
                            "Keputusan": "Ditemukan",
                        }
                    )

                elapsed_ms = (perf_counter() - started) * 1000
                return previous, comparisons, elapsed_ms, trace

            comparisons += 1
            is_after_target = checked_name > normalized_target

            if record_steps:
                trace.append(
                    {
                        "Iterasi": len(trace) + 1,
                        "Tahapan": "Pencarian Berurutan",
                        "Indeks Diperiksa": previous,
                        "Nama Diperiksa": checked_name,
                        "Keputusan": (
                            "Target lebih kecil, hentikan pencarian"
                            if is_after_target
                            else "Lanjut ke indeks berikutnya"
                        ),
                    }
                )

            if is_after_target:
                break

            previous += 1

    elapsed_ms = (perf_counter() - started) * 1000
    return -1, comparisons, elapsed_ms, trace
