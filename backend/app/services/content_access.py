"""Shared authorization rules for posts and other user-owned content."""

from fastapi import HTTPException


async def can_view_post(db, viewer: dict, post: dict) -> bool:
    """Return whether a viewer may access a post."""

    viewer_id = viewer.get("_id")
    author_id = post.get("author_id")

    if viewer_id is None or author_id is None:
        return False

    # The author can always view their own post.
    if viewer_id == author_id:
        return True

    # An explicitly private post is visible only to its author.
    if post.get("visibility") == "private":
        return False

    # The author must still have an active account.
    author = await db.users.find_one(
        {"_id": author_id, "status": "active"},
        {"_id": 1, "is_private": 1},
    )

    if not author:
        return False

    # Public accounts allow access without a follow relationship.
    if not author.get("is_private", False):
        return True

    # Private accounts require an approved, active follow relationship.
    follow = await db.follows.find_one(
        {
            "follower_id": viewer_id,
            "followee_id": author_id,
        },
        {"_id": 1},
    )

    return follow is not None


async def get_viewable_post(db, viewer: dict, post_id):
    """Fetch a post only when the viewer is authorized to access it."""

    post = await db.posts.find_one({"_id": post_id})

    if not post or not await can_view_post(db, viewer, post):
        raise HTTPException(404, "Post not found")

    return post
