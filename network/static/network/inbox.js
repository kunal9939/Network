document.addEventListener('DOMContentLoaded', function() {

    const followButton = document.querySelector('#follow');
    if (followButton) {
        followButton.addEventListener('click', follow);
    }

    const unfollowButton = document.querySelector('#unfollow');
    if (unfollowButton) {
        unfollowButton.addEventListener('click', unfollow);
    }

});

function follow() {
    console.log("Follow function called");
    const userId = document.querySelector('#follow').dataset.userId;
    
    fetch(`/follow/${userId}`, {
        method: 'PUT',
    })
    .then(response => {
        if (response.ok) {
            const followButton = document.querySelector('#follow');
            followButton.innerHTML = "Unfollow"
            followButton.id = "unfollow"
            followButton.className = "btn btn-primary"

            followButton.removeEventListener('click', follow);
            followButton.addEventListener('click', unfollow);

            const follower = document.querySelector('#follower');
            follower.innerHTML = Number(follower.innerHTML) + 1;
        }
        else {
            console.log(response)
        }
    });
}


function unfollow() {
    console.log("Unfollow function called");
    const userId = document.querySelector('#unfollow').dataset.userId;
    
    fetch(`/unfollow/${userId}`, {
        method: 'PUT',
    })
    .then(response => {
        if (response.ok) {
            const unfollowButton = document.querySelector('#unfollow');
            unfollowButton.innerHTML = "Follow"
            unfollowButton.id = "follow"
            unfollowButton.className = "btn btn-outline-primary"

            unfollowButton.removeEventListener('click', unfollow);
            unfollowButton.addEventListener('click', follow);

            const follower = document.querySelector('#follower');
            follower.innerHTML = Number(follower.innerHTML) - 1;
        }
        else {
            console.log(response)
        }
    });
}
