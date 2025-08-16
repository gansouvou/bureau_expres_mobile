document.addEventListener('DOMContentLoaded', () => {

    // 1.Animation du menu de navigation
    const nav = document.querySelector('.nav');
    const toggleMenu = document.querySelector('.toggle-menu');

    if (toggleMenu) {
        toggleMenu.addEventListener('click', () => {
        nav.classList.toggle('active');
        toggleMenu.classList.toggle('active');
    });
    }

     //2. Apparition progressive des sections
    const observer = new IntersectionObserver(entries => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('visible');
                observer.unobserve(entry.target);
            }
        });
    }, { threshold: 0.2 });

    document.querySelectorAll('.section').forEach(section => {
        observer.observe(section);
    });

});


