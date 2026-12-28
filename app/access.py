def allowed_ids(chunks, groups):
    """Positions of the chunks these groups may read. Runs before any ranking."""
    return [i for i, c in enumerate(chunks) if c["access"] in groups]