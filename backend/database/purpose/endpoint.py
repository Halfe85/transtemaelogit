PURPOSES = {
    "load_routes": ("app", """SELECT content_path,content_key,action_key,requires_auth,required_role
        FROM portal.content_routes WHERE enabled""", "all"),
}
