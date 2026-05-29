// WEWA GO - JavaScript for Tailwind + Django Templates

document.addEventListener('DOMContentLoaded', function () {
    // Initialize Lucide icons
    if (window.lucide) {
        lucide.createIcons();
    }

    // Smooth scroll for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(link => {
        link.addEventListener('click', function (e) {
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                e.preventDefault();
                target.scrollIntoView({ behavior: 'smooth' });
            }
        });
    });

    // Mobile menu toggle
    const mobileMenuButton = document.getElementById('mobile-menu-button');
    const mobileMenu = document.getElementById('mobile-menu');
    if (mobileMenuButton && mobileMenu) {
        mobileMenuButton.addEventListener('click', function () {
            mobileMenu.classList.toggle('hidden');
        });
    }

    // Close mobile menu when clicking outside
    document.addEventListener('click', function (e) {
        if (mobileMenu && !mobileMenu.contains(e.target) && !mobileMenuButton.contains(e.target)) {
            mobileMenu.classList.add('hidden');
        }
    });

    // Handle details/summary for accordion
    document.querySelectorAll('details').forEach(detail => {
        detail.addEventListener('toggle', function () {
            // Close other details when opening a new one
            if (this.open) {
                document.querySelectorAll('details').forEach(other => {
                    if (other !== this && other.open) {
                        other.open = false;
                    }
                });
            }
        });
    });

    // Form validation helpers
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function (e) {
            // Add loading state to submit button
            const submitBtn = form.querySelector('button[type="submit"]');
            if (submitBtn && !form.classList.contains('no-loading')) {
                submitBtn.disabled = true;
                const originalText = submitBtn.textContent;
                submitBtn.textContent = 'En cours...';
                form.addEventListener('reset', function () {
                    submitBtn.disabled = false;
                    submitBtn.textContent = originalText;
                }, { once: true });
            }
        });
    });

    // Add active state to navigation items
    const currentPath = window.location.pathname;
    document.querySelectorAll('nav a').forEach(link => {
        if (link.getAttribute('href') === currentPath || currentPath.startsWith(link.getAttribute('href'))) {
            link.classList.add('active');
        }
    });
});

// Export functions for use in templates
window.WEWA = {
    // Utility function for API calls
    async fetchAPI(url, options = {}) {
        try {
            const response = await fetch(url, {
                headers: {
                    'Content-Type': 'application/json',
                    ...options.headers,
                },
                ...options,
            });
            if (!response.ok) {
                throw new Error(`API Error: ${response.status}`);
            }
            return await response.json();
        } catch (error) {
            console.error('API Error:', error);
            throw error;
        }
    },

    // Show notification
    notify(message, type = 'info') {
        // Simple notification - can be enhanced with a toast library
        alert(message);
    },

    // Format currency
    formatCurrency(amount) {
        return `${amount.toLocaleString('fr-CD')}FC`;
    },

    // Format date
    formatDate(date) {
        return new Date(date).toLocaleDateString('fr-CD');
    },
};
