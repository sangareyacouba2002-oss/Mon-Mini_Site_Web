function confirmLogout(){
    Swal.fire({
        title: 'Déconnexion',
        text: "Voulez-vous vraiment vous déconnecter ?",
        icon:'warning',
        showCancelButton:true,
        confirmButtonText:"Oui, je confirmes ma déconnexion",
        cancelButtonText: 'Non, annuler',
        background:'#1e1e2f',
        color:'#fff',
        confirmButtonColor:'#e63946',
        cancelButtonColor:'#457b9d',
        borderRadius:'15px',
        showClass:{
            popup:'animate__animated animate__fadeInDown'
        },
        hideClass:{
            popup: 'animate__animated animate__fadeOutUp'
        },

    }).then((result) => {
        if (result.isConfirmed){
            window.location.href = "/logout";
        }
    });
}