function getCookie(name){
        let cookieValue= null;
        if (document.cookie && document.cookie !== ''){
            const cookies = document.cookie.split(';');
            for ( i = 0; i < cookies.length; i++) {
                let cookie = cookies[i].trim();
                if (cookie.substring(0,name.length + 1)===(name + '=')){
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }
    async function handleRequest(pk, action){
        const url = action ==='accept'? `/friends/accepter/${pk}/`:`/friends/refuser/${pk}/`;
        const response = await fetch(url, {method:'POST', headers:{'X-CSRFToken':getCookie('csrftoken'),'Content-type':'application/json'},
        });
        const data = await response.json();
        const card = document.getElementById(`u-${pk}`);
        if (response.ok && data.status ==='ok'){
                if (card){
                card.classList.add('hide');
                setTimeout(()=>card.remove(),300);
            }
        }
    }
    async function sendRequest(userId){

        const url =  `/friends/envoyer/${userId}/`;
        const response = await fetch(url, {method:'POST', headers:{'X-CSRFToken':getCookie('csrftoken'),'Content-type':'application/json'}
        });
        const data = await response.json();
        if (response.ok && data.status ==='ok'){
            const card = document.getElementById(`sug-${userId }`);
            const btn = card.querySelector('.btn');
            btn.textContent = 'Demande envoyée'
            btn.disabled = true;
            btn.classList.remove('btn-outline');
            btn.classList.add('btn-disabled');
        } else{
            alert(data.message || data.error);
        }
    }

