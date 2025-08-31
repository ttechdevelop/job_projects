document.addEventListener('DOMContentLoaded', function () {
    const menuToggle = document.getElementById('menu-toggle');
    const mainMenu = document.getElementById('main-menu');
    const overlay = document.getElementById('overlay');

    if (menuToggle && mainMenu && overlay) {
        // Функция для открытия/закрытия меню
        function toggleMenu() {
            menuToggle.classList.toggle('active');
            mainMenu.classList.toggle('active');
            overlay.classList.toggle('active');
        }

        // Открываем/закрываем по клику на "бургер"
        menuToggle.addEventListener('click', toggleMenu);

        // Закрываем по клику на оверлей
        overlay.addEventListener('click', toggleMenu);
    }
});