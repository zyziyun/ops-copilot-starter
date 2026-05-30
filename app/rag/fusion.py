def rrf_merge(ranked_lists: list[list], k: int = 60, top_n: int = 10) -> list:
    # TODO (write together, C2): Reciprocal Rank Fusion. For each ranked list,
    # add 1/(k + rank + 1) to each chunk's score (rank is 0-based), keep a
    # by_id map, then return the top_n chunks sorted by score descending.
    raise NotImplementedError("C2: implement rrf_merge")
