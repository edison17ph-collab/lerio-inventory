document.addEventListener("DOMContentLoaded", function () {
    setTimeout(() => {
        document.querySelectorAll('.toast-message').forEach(toast => {
            toast.style.opacity = "0";
            setTimeout(() => toast.remove(), 500);
        });
    }, 3000);
});