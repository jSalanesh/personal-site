document.documentElement.classList.add('js');

document.addEventListener('DOMContentLoaded', function () {
    const currentPage = window.location.pathname.split('/').pop() || 'index.html';
    const nav = document.querySelector('.site-nav');
    const menuToggle = document.querySelector('.menu-toggle');

    document.querySelectorAll('.site-nav > a').forEach(function (link) {
        if (link.getAttribute('href') === currentPage) {
            link.setAttribute('aria-current', 'page');
        }
    });

    if (menuToggle && nav) {
        function closeMenu() {
            nav.classList.remove('is-open');
            menuToggle.setAttribute('aria-expanded', 'false');
        }

        menuToggle.addEventListener('click', function () {
            const isOpen = nav.classList.toggle('is-open');
            menuToggle.setAttribute('aria-expanded', String(isOpen));
        });

        document.addEventListener('keydown', function (event) {
            if (event.key === 'Escape' && nav.classList.contains('is-open')) {
                closeMenu();
                menuToggle.focus();
            }
        });

        document.addEventListener('click', function (event) {
            if (!event.target.closest('.site-header')) closeMenu();
        });

        nav.addEventListener('click', function (event) {
            if (event.target.closest('a')) closeMenu();
        });

        window.matchMedia('(min-width: 761px)').addEventListener('change', closeMenu);
    }

    const copyButton = document.querySelector('[data-copy-brief]');
    const copyStatus = document.querySelector('.copy-status');

    if (copyButton && copyStatus) {
        copyButton.addEventListener('click', async function () {
            const template = 'Hi Joseph,\n\nI’m looking for help with: \nMy business / team: \nTools we use: \nHours and time zone: \nIdeal start date: \n\nLet’s talk about whether this would be a good fit.';
            try {
                await navigator.clipboard.writeText(template);
                copyStatus.textContent = 'Copied. Paste it into your LinkedIn or OnlineJobs.ph message.';
            } catch {
                copyStatus.textContent = 'Copy isn’t available here. You can use the prompts above in your message.';
            }
        });
    }
});
