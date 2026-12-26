// Close the mobile menu after following a navigation link.
document.addEventListener('click', (event) => {
    const link = event.target.closest('#mainNavbar a');
    const menu = document.getElementById('mainNavbar');
    if (link && menu?.classList.contains('show') && window.bootstrap) {
        window.bootstrap.Collapse.getOrCreateInstance(menu).hide();
    }
});
