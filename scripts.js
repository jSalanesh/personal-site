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

    const workflowTabs = Array.from(document.querySelectorAll('[data-workflow-tab]'));
    if (workflowTabs.length) {
        function selectWorkflow(tab, moveFocus) {
            workflowTabs.forEach(function (item) {
                const selected = item === tab;
                item.setAttribute('aria-selected', String(selected));
                item.tabIndex = selected ? 0 : -1;
                document.getElementById(item.getAttribute('aria-controls')).hidden = !selected;
            });
            if (moveFocus) tab.focus();
        }

        workflowTabs.forEach(function (tab, index) {
            tab.addEventListener('click', function () { selectWorkflow(tab, false); });
            tab.addEventListener('keydown', function (event) {
                let next;
                if (event.key === 'ArrowRight') next = (index + 1) % workflowTabs.length;
                if (event.key === 'ArrowLeft') next = (index - 1 + workflowTabs.length) % workflowTabs.length;
                if (event.key === 'Home') next = 0;
                if (event.key === 'End') next = workflowTabs.length - 1;
                if (next !== undefined) {
                    event.preventDefault();
                    selectWorkflow(workflowTabs[next], true);
                }
            });
        });
        selectWorkflow(workflowTabs[0], false);
    }

    const filterButtons = document.querySelectorAll('[data-project-filter]');
    const projectCards = document.querySelectorAll('[data-project-category]');
    const projectCount = document.querySelector('.project-count');
    filterButtons.forEach(function (button) {
        button.addEventListener('click', function () {
            const filter = button.dataset.projectFilter;
            let count = 0;
            filterButtons.forEach(function (item) {
                item.setAttribute('aria-pressed', String(item === button));
            });
            projectCards.forEach(function (card) {
                const matches = filter === 'all' || card.dataset.projectCategory === filter;
                card.hidden = !matches;
                if (matches) count += 1;
            });
            if (projectCount) projectCount.textContent = count + (count === 1 ? ' personal project' : ' personal projects');
        });
    });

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
