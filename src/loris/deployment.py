"""Cloud runtime configuration and a shared-password gate for prototype access."""
import hashlib
import hmac
import os
from pathlib import Path


def upload_storage(root):
    return Path(os.environ.get('G15_UPLOAD_DIR') or Path(root) / 'data/uploads')


def require_access(st):
    """Local development stays unchanged; cloud deployments require a configured hash.

    This is a shared prototype password, not per-user identity or enterprise SSO.
    TLS is provided by the hosting service. Never persist the entered password.
    """
    cloud = os.environ.get('G15_CLOUD') == '1'
    digest = os.environ.get('G15_PASSWORD_SHA256', '')
    if not cloud and not digest:
        return
    if len(digest) != 64 or any(c not in '0123456789abcdef' for c in digest):
        st.error('Cloud access is not configured. Set G15_PASSWORD_SHA256 before sharing this app.')
        st.stop()
    if st.session_state.get('_g15_access') != digest:
        st.title('G1.5 Validator · Login')
        with st.form('g15_login'):
            password = st.text_input('Access password', type='password')
            submitted = st.form_submit_button('Sign in')
        if submitted:
            actual = hashlib.sha256(password.encode('utf-8')).hexdigest()
            if hmac.compare_digest(actual, digest):
                st.session_state['_g15_access'] = digest
                st.rerun()
            else:
                st.error('Incorrect access password.')
        st.stop()
    if st.sidebar.button('Sign out'):
        # Clear reviewed data and temporary editor contents on logout too.
        st.session_state.clear()
        st.rerun()
