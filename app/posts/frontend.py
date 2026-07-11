import base64
import urllib.parse

import requests
import streamlit as st

API_URL = "http://localhost:8000"

st.set_page_config(page_title="Simple Social", layout="wide")

if "token" not in st.session_state:
    st.session_state.token = None
if "user" not in st.session_state:
    st.session_state.user = None


def api_error(response):
    try:
        data = response.json()
        detail = data.get("detail", data)
    except Exception:
        detail = response.text
    return str(detail)


def get_headers():
    if st.session_state.token:
        return {"Authorization": f"Bearer {st.session_state.token}"}
    return {}


def login_page():
    st.title("🚀 Welcome to Simple Social")

    email = st.text_input("Email")
    password = st.text_input("Password", type="password")

    if not (email and password):
        st.info("Enter your email and password.")
        return

    c1, c2 = st.columns(2)

    with c1:
        if st.button("Login", type="primary", use_container_width=True):
            response = requests.post(
                f"{API_URL}/auth/jwt/login",
                data={"username": email, "password": password},
            )
            if response.status_code != 200:
                st.error(api_error(response))
                return

            st.session_state.token = response.json()["access_token"]

            me = requests.get(
                f"{API_URL}/auth/users/me",
                headers=get_headers(),
            )

            if me.status_code == 200:
                st.session_state.user = me.json()
                st.rerun()

            st.error(api_error(me))

    with c2:
        if st.button("Sign Up", use_container_width=True):
            response = requests.post(
                f"{API_URL}/auth/register",
                json={"email": email, "password": password},
            )
            if response.status_code == 201:
                st.success("Account created successfully. Login now.")
            else:
                st.error(api_error(response))


def upload_page():
    st.title("📸 Upload")

    uploaded = st.file_uploader(
        "Choose media",
        type=["png", "jpg", "jpeg", "mp4", "mov", "avi", "mkv", "webm"],
    )

    caption = st.text_area("Caption")

    if uploaded and st.button("Share", type="primary"):
        files = {
            "file": (
                uploaded.name,
                uploaded.getvalue(),
                uploaded.type,
            )
        }

        response = requests.post(
            f"{API_URL}/posts/upload",
            files=files,
            data={"caption": caption},
            headers=get_headers(),
        )

        if response.status_code == 200:
            st.success("Uploaded!")
            st.rerun()
        else:
            st.error(api_error(response))


def encode_text(text: str):
    if not text:
        return ""
    return urllib.parse.quote(base64.b64encode(text.encode()).decode())


def transformed_url(url: str, caption: str = "", video=False):
    transform = ""

    if video:
        transform = "w-400,h-200,cm-pad_resize,bg-blurred"

    if caption and not video:
        transform = (
            f"l-text,ie-{encode_text(caption)},"
            "ly-N20,lx-20,fs-100,"
            "co-white,bg-000000A0,l-end"
        )

    if not transform:
        return url

    parts = url.split("/")
    base = "/".join(parts[:4])
    path = "/".join(parts[4:])
    return f"{base}/tr:{transform}/{path}"


def feed_page():
    st.title("🏠 Feed")

    response = requests.get(
        f"{API_URL}/posts/feed",
        headers=get_headers(),
    )

    if response.status_code != 200:
        st.error(api_error(response))
        return

    posts = response.json()

    if not posts:
        st.info("No posts yet.")
        return

    for post in posts:
        st.divider()

        left, right = st.columns([6, 1])

        with left:
            st.markdown(f"**{post['owner']['email']}** • " f"{post['created_at'][:10]}")

        with right:
            if post.get("is_owner"):
                if st.button("🗑️", key=f"del_{post['id']}"):
                    r = requests.delete(
                        f"{API_URL}/posts/remove/{post['id']}",
                        headers=get_headers(),
                    )
                    if r.status_code == 200:
                        st.success("Deleted")
                        st.rerun()
                    else:
                        st.error(api_error(r))

        if post["file_type"].startswith("image/"):
            st.image(
                transformed_url(post["url"], post.get("caption", "")),
                width=350,
            )
        else:
            st.video(
                transformed_url(
                    post["url"],
                    video=True,
                ),
            )
            if post.get("caption"):
                st.caption(post["caption"])


if st.session_state.user is None:
    login_page()
else:
    st.sidebar.title(f"👋 {st.session_state.user['email']}")

    if st.sidebar.button("Logout"):
        st.session_state.user = None
        st.session_state.token = None
        st.rerun()

    page = st.sidebar.radio(
        "Navigation",
        ["Feed", "Upload"],
    )

    if page == "Feed":
        feed_page()
    else:
        upload_page()
