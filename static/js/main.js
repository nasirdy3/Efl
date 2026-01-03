// EFL - eFootball League System - Main JavaScript
console.log('EFL - eFootball League System initialized');

// Mobile Menu Toggle
const menuToggle = document.getElementById('menuToggle');
const navMenu = document.getElementById('navMenu');

function toggleMenu() {
    const isActive = menuToggle.classList.toggle('active');
    navMenu.classList.toggle('active');
    menuToggle.setAttribute('aria-expanded', isActive);
    
    // Manage accessibility
    if (isActive) {
        navMenu.removeAttribute('aria-hidden');
        navMenu.removeAttribute('inert');
        // Move focus to first link
        const firstLink = navMenu.querySelector('.nav-link');
        if (firstLink) {
            setTimeout(() => firstLink.focus(), 100);
        }
    } else {
        navMenu.setAttribute('aria-hidden', 'true');
        navMenu.setAttribute('inert', '');
    }
}

function closeMenu(returnFocus = false) {
    // Only close if menu is actually open
    if (!navMenu.classList.contains('active')) {
        return;
    }
    
    menuToggle.classList.remove('active');
    navMenu.classList.remove('active');
    menuToggle.setAttribute('aria-expanded', 'false');
    navMenu.setAttribute('aria-hidden', 'true');
    navMenu.setAttribute('inert', '');
    
    // Only return focus if explicitly requested (e.g., when using ESC key)
    if (returnFocus) {
        menuToggle.focus();
    }
}

if (menuToggle && navMenu) {
    // Click event
    menuToggle.addEventListener('click', toggleMenu);

    // Keyboard support (Enter and Space)
    menuToggle.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' || e.key === ' ') {
            e.preventDefault();
            toggleMenu();
        }
    });

    // Close menu when clicking a link (don't return focus)
    const navLinks = document.querySelectorAll('.nav-link');
    navLinks.forEach(link => {
        link.addEventListener('click', () => closeMenu(false));
    });

    // Close menu when clicking outside (don't return focus)
    document.addEventListener('click', (e) => {
        if (!menuToggle.contains(e.target) && !navMenu.contains(e.target)) {
            closeMenu(false);
        }
    });
}

// Navbar Scroll Effect
const mainNav = document.getElementById('mainNav');
if (mainNav) {
    window.addEventListener('scroll', () => {
        if (window.scrollY > 50) {
            mainNav.classList.add('scrolled');
        } else {
            mainNav.classList.remove('scrolled');
        }
    });
}

// Create Particle Effects
function createParticles() {
    const particlesContainer = document.getElementById('particles');
    if (!particlesContainer) return;

    const particleCount = 30;
    
    for (let i = 0; i < particleCount; i++) {
        const particle = document.createElement('div');
        particle.className = 'particle';
        
        // Random position
        particle.style.left = Math.random() * 100 + '%';
        particle.style.top = Math.random() * 100 + '%';
        
        // Random animation delay
        particle.style.animationDelay = Math.random() * 8 + 's';
        
        // Random animation duration
        particle.style.animationDuration = (Math.random() * 4 + 4) + 's';
        
        particlesContainer.appendChild(particle);
    }
}

// Initialize particles on load
window.addEventListener('load', createParticles);

// Smooth Scroll for Anchor Links
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
});

// Add animation to cards on scroll
const observerOptions = {
    threshold: 0.1,
    rootMargin: '0px 0px -100px 0px'
};

const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
        if (entry.isIntersecting) {
            entry.target.classList.add('slide-up');
            observer.unobserve(entry.target);
        }
    });
}, observerOptions);

// Observe all cards
document.addEventListener('DOMContentLoaded', () => {
    const cards = document.querySelectorAll('.card, .match-card');
    cards.forEach(card => {
        observer.observe(card);
    });
});

// Live Match Score Animation
const liveScores = document.querySelectorAll('.match-score');
liveScores.forEach(score => {
    if (score.closest('.match-card').querySelector('.live-indicator')) {
        setInterval(() => {
            score.style.transform = 'scale(1.05)';
            setTimeout(() => {
                score.style.transform = 'scale(1)';
            }, 200);
        }, 3000);
    }
});

// Add glow effect on hover for interactive elements
const glowElements = document.querySelectorAll('.btn, .nav-link, .card');
glowElements.forEach(element => {
    element.addEventListener('mouseenter', function(e) {
        const rect = this.getBoundingClientRect();
        const x = e.clientX - rect.left;
        const y = e.clientY - rect.top;
        
        const ripple = document.createElement('span');
        ripple.style.position = 'absolute';
        ripple.style.left = x + 'px';
        ripple.style.top = y + 'px';
        ripple.style.width = '0';
        ripple.style.height = '0';
        ripple.style.borderRadius = '50%';
        ripple.style.background = 'rgba(255, 215, 0, 0.3)';
        ripple.style.transform = 'translate(-50%, -50%)';
        ripple.style.transition = 'width 0.6s, height 0.6s, opacity 0.6s';
        ripple.style.pointerEvents = 'none';
        
        this.style.position = 'relative';
        this.style.overflow = 'hidden';
        this.appendChild(ripple);
        
        setTimeout(() => {
            ripple.style.width = '300px';
            ripple.style.height = '300px';
            ripple.style.opacity = '0';
        }, 10);
        
        setTimeout(() => {
            ripple.remove();
        }, 600);
    });
});

// Auto-refresh live matches (if on live matches page)
if (window.location.pathname.includes('live')) {
    setInterval(() => {
        // You can implement AJAX refresh here if needed
        console.log('Checking for live match updates...');
    }, 30000); // Every 30 seconds
}

// Format numbers with commas
function formatNumber(num) {
    return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",");
}

// Apply number formatting to stats
document.querySelectorAll('.stat-number').forEach(el => {
    const num = parseInt(el.textContent);
    if (!isNaN(num)) {
        el.textContent = formatNumber(num);
    }
});

// Add loading state to buttons
document.querySelectorAll('.btn').forEach(btn => {
    btn.addEventListener('click', function(e) {
        if (this.classList.contains('loading')) {
            e.preventDefault();
            return;
        }
        
        // Add your loading logic here if needed
    });
});

// Keyboard navigation for accessibility
document.addEventListener('keydown', (e) => {
    // ESC key closes mobile menu and returns focus
    if (e.key === 'Escape' && navMenu && navMenu.classList.contains('active')) {
        closeMenu(true);
    }
});

// Performance optimization: Lazy load images
if ('loading' in HTMLImageElement.prototype) {
    const images = document.querySelectorAll('img[loading="lazy"]');
    images.forEach(img => {
        img.src = img.dataset.src;
    });
} else {
    // Fallback for browsers that don't support lazy loading
    const script = document.createElement('script');
    script.src = 'https://cdnjs.cloudflare.com/ajax/libs/lazysizes/5.3.2/lazysizes.min.js';
    document.body.appendChild(script);
}

// Console Easter Egg
console.log('%cEFL - eFootball League System', 'color: #FFD700; font-size: 20px; font-weight: bold; text-shadow: 0 0 10px rgba(255,215,0,0.5);');
console.log('%cWhere Mobile Gamers Play Like Pros', 'color: #0047AB; font-size: 14px;');
console.log('%c⚽ Ready to compete? Join the league!', 'color: #DC143C; font-size: 12px;');
