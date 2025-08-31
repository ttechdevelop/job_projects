document.addEventListener('DOMContentLoaded', function() {
    const phoneInput = document.getElementById('phone-input');
    if (!phoneInput) return;

    IMask(phoneInput, {
        mask: '+{7} (000) 000-00-00'
    });
});