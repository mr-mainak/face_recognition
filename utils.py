def is_inside(outer, inner):
    """
    Check if the inner bounding box is fully inside the outer bounding box.
    
    Parameters:
        outer (tuple): (top, right, bottom, left) of the outer box
        inner (tuple): (top, right, bottom, left) of the inner box
    
    Returns:
        bool: True if inner is inside outer, False otherwise
    """
    outer_top, outer_right, outer_bottom, outer_left = outer
    inner_top, inner_right, inner_bottom, inner_left = inner
    
    return (outer_top <= inner_top *4  and
            outer_right >= inner_right *4  and
            outer_bottom >= inner_bottom * 4 and
            outer_left <= inner_left * 4)