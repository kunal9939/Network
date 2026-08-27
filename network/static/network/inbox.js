document.addEventListener('DOMContentLoaded', function() {

    const followButton = document.querySelector('#follow');
    if (followButton) {
        followButton.addEventListener('click', follow);
    };

    const unfollowButton = document.querySelector('#unfollow');
    if (unfollowButton) {
        unfollowButton.addEventListener('click', unfollow);
    };

    const likeButtons = document.querySelectorAll('.like-button');
    likeButtons.forEach(button => {
        button.addEventListener('click', handleLike);
    });

    const unlikeButtons = document.querySelectorAll('.unlike-button');
    unlikeButtons.forEach(button => {
        button.addEventListener('click', handleUnlike);
    });

    // // Selecting all the edit-post-area and edit-post-button 
    // const editAreas = document.querySelectorAll('.edit-post-area');
    // const editPostButtons = document.querySelectorAll('.edit-post-button');
    
    // // Disabling every edit-post-area
    // editAreas.forEach(area => {
    //     area.style.display = "none";
    // });

    // // Disabling evey edit-post-button 
    // editPostButtons.forEach(button => {
    //     button.style.display = "none";
    // });


    const editButtons = document.querySelectorAll('.edit-post');
    editButtons.forEach(button => {
        button.addEventListener('click', () => {
            editPost(button.dataset.postId);
        });
    });

});


// Because we have to create two anonymous functions which will never be equal
// Wheareas a reference function will be same.
function handleLike(event) {
    const postId = event.currentTarget.dataset.postId;
    like(postId);
}

function handleUnlike(event) {
    const postId = event.currentTarget.dataset.postId;
    unlike(postId);
}



// Calling the APIs to update the followers and likes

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


function like(postId) {
    console.log("Like function is called.")
    
    fetch(`/like/${postId}`, {
        method: 'PUT'
    })
    .then(response => {
        if (response.ok) {
            const likeButton = document.querySelector(`#like${postId}`);
            likeButton.id = `unlike${postId}`
            likeButton.className = "unlike-button btn btn-danger"

            likeButton.removeEventListener('click', handleLike);
            likeButton.addEventListener('click', handleUnlike);

            const likeCount = document.querySelector(`#likes-count${postId}`);
            likeCount.innerHTML = Number(likeCount.innerHTML) + 1;
        }
        else {
            console.log(response)
        }
    })
}


function unlike(postId) {
    console.log("Unlike function is called.")

    fetch(`/unlike/${postId}`, {
        method: 'PUT'
    })
    .then(response => {
        if (response.ok) {
            const unlikeButton = document.querySelector(`#unlike${postId}`);
            unlikeButton.id = `like${postId}`
            unlikeButton.className = "like-button btn btn-outline-danger"

            unlikeButton.removeEventListener('click', handleUnlike);
            unlikeButton.addEventListener('click', handleLike);

            const likeCount = document.querySelector(`#likes-count${postId}`);
            likeCount.innerHTML = Number(likeCount.innerHTML) - 1;
        }
        else {
            console.log(response)
        }
    })
}


function editPost(postId) {
    console.log("Edit post button clicked")

    const editButton = document.querySelector(`#edit-post${postId}`)
    const postContent = document.querySelector(`#post-content${postId}`);
    const postTime = document.querySelector(`#post-timing${postId}`);
    const postLikes = document.querySelector(`#likes-count${postId}`);

    editButton.style.display = "none"
    postContent.style.display = "none"
    postTime.style.display = "none"
    postLikes.style.display = "none"

    const postLikeButton = document.querySelector(`#like${postId}`);
    if (postLikeButton) {
        postLikeButton.style.display = "none"
    }

    const postUnlikeButton = document.querySelector(`#unlike${postId}`);
    if (postUnlikeButton) {
        postUnlikeButton.style.display = "none"
    }

    const newTextarea = `<textarea id="edit-content${postId}" class="post-content" name="content">${postContent.innerHTML}</textarea>`;
    const postButton = `<button id="post-button${postId}" class="btn btn-primary">Post</button>`

    postLikes.insertAdjacentHTML(
        "afterend",
        newTextarea + postButton
    );

    document.querySelector(`#post-button${postId}`).addEventListener('click', () => {
        const newContent = document.querySelector(`#edit-content${postId}`).value;

        fetch(`/edit/${postId}`, {
            method: 'PUT',
            body: JSON.stringify({
                content: newContent
            })
        })
        .then(response => {
            if (response.ok) {
                postContent.innerHTML = newContent;

                document.querySelector(`#edit-content${postId}`).remove();                
                document.querySelector(`#post-button${postId}`).remove();                

                editButton.style.display = "inline"
                postContent.style.display = "block"
                postTime.style.display = "block"
                postLikes.style.display = "inline"

                if (postLikeButton) {
                    postLikeButton.style.display = "inline";
                }

                if (postUnlikeButton) {
                    postUnlikeButton.style.display = "inline";
                }
            }
        })
    })
}