"""Client module for fetching vitalDB cases."""


def fetch_case(case_id, track_names=None):
    """
    Fetch a case from vitalDB by case ID.
    
    Args:
        case_id: The ID of the case to fetch.
        track_names: List of track names to fetch. If None, fetches common vital signs.
        
    Returns:
        A numpy array or dict containing the case data, or None if not found.
        
    Raises:
        ValueError: If the case_id is invalid.
    """
    # Lazy import of vitaldb
    import vitaldb
    
    try:
        # If no track names specified, get available tracks for this case
        if track_names is None:
            tracks_df = vitaldb.get_track_names([case_id])
            if tracks_df.empty:
                return None
            available_tracks = tracks_df.iloc[0]['tnames']
            # Get first 5 common tracks or all if less
            track_names = available_tracks[:5] if len(available_tracks) > 5 else available_tracks
        
        case_data = vitaldb.load_case(case_id, track_names)
        return case_data
    except Exception as e:
        if "invalid" in str(e).lower() or "not found" in str(e).lower():
            raise ValueError(f"Invalid case ID: {case_id}") from e
        raise
