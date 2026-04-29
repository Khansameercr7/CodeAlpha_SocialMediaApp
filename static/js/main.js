// ─── CSRF Helper ─────────────────────────────────────────────────────────────
function getCsrfToken() {
    return document.cookie
        .split('; ')
        .find(row => row.startsWith('csrftoken='))
        ?.split('=')[1];
}

// ─── Like Button ──────────────────────────────────────────────────────────────
document.addEventListener('click', function (e) {
    const likeBtn = e.target.closest('.like-btn');
    if (!likeBtn) return;

    const url = likeBtn.dataset.url;
    const countEl = likeBtn.querySelector('.like-count');

    fetch(url, {
        method: 'POST',
        headers: {
            'X-CSRFToken': getCsrfToken(),
            'X-Requested-With': 'XMLHttpRequest',
        },
    })
    .then(res => res.json())
    .then(data => {
        if (data.liked) {
            likeBtn.classList.add('liked');
        } else {
            likeBtn.classList.remove('liked');
        }
        countEl.textContent = data.likes_count;
    })
    .catch(err => console.error('Like error:', err));
});

// ─── Follow Button ────────────────────────────────────────────────────────────
document.addEventListener('click', function (e) {
    const followBtn = e.target.closest('.follow-btn');
    if (!followBtn) return;

    const url = followBtn.dataset.url;
    const username = followBtn.dataset.username;

    fetch(url, {
        method: 'POST',
        headers: {
            'X-CSRFToken': getCsrfToken(),
            'X-Requested-With': 'XMLHttpRequest',
        },
    })
    .then(res => res.json())
    .then(data => {
        if (data.following) {
            followBtn.textContent = 'Following';
            followBtn.classList.remove('btn-outline', 'btn-primary');
            followBtn.classList.add('btn-following');
        } else {
            followBtn.textContent = 'Follow';
            followBtn.classList.remove('btn-following', 'btn-primary');
            followBtn.classList.add('btn-outline');
        }

        // Update follower count on profile page if present
        const followerCountEl = document.querySelector('.followers-count');
        if (followerCountEl && data.followers_count !== undefined) {
            followerCountEl.textContent = data.followers_count;
        }
    })
    .catch(err => console.error('Follow error:', err));
});

// ─── Auto-dismiss alerts ──────────────────────────────────────────────────────
document.querySelectorAll('.alert').forEach(alert => {
    setTimeout(() => {
        alert.style.transition = 'opacity 0.5s';
        alert.style.opacity = '0';
        setTimeout(() => alert.remove(), 500);
    }, 3000);
});

// ─── Character count on post textarea ────────────────────────────────────────
const postInput = document.querySelector('.post-input');
if (postInput) {
    const maxLen = 500;
    const counterEl = document.createElement('small');
    counterEl.style.cssText = 'color: var(--text-dim); font-size: 12px; display: block; text-align: right; margin-top: 4px;';
    counterEl.textContent = `0 / ${maxLen}`;
    postInput.parentNode.insertBefore(counterEl, postInput.nextSibling);

    postInput.addEventListener('input', () => {
        const len = postInput.value.length;
        counterEl.textContent = `${len} / ${maxLen}`;
        counterEl.style.color = len > maxLen * 0.9 ? 'var(--danger)' : 'var(--text-dim)';
    });
}
