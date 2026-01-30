/**
 * GSAP Animations
 * Handles smooth animations and transitions
 */

class AnimationController {
    constructor() {
        this.timeline = gsap.timeline();
    }

    // Animate input card entrance
    animateCardEntrance() {
        const card = document.getElementById('input-card');
        if (!card) return;

        gsap.from(card, {
            opacity: 0,
            y: 50,
            duration: 0.8,
            ease: 'back.out'
        });
    }

    // Animate floating stats
    animateStats() {
        const stats = document.querySelectorAll('.stat-item');
        stats.forEach((stat, index) => {
            gsap.from(stat, {
                opacity: 0,
                y: 30,
                duration: 0.6,
                delay: index * 0.1,
                ease: 'back.out'
            });
        });
    }

    // Button click animation
    animateButtonClick(button) {
        gsap.to(button, {
            scale: 0.95,
            duration: 0.1,
            yoyo: true,
            repeat: 1,
            ease: 'power2.out'
        });

        // Particle burst effect
        this.createParticleBurst(button);
    }

    // Create particle burst effect
    createParticleBurst(element) {
        const rect = element.getBoundingClientRect();
        const x = rect.left + rect.width / 2;
        const y = rect.top + rect.height / 2;

        for (let i = 0; i < 8; i++) {
            const particle = document.createElement('div');
            particle.style.position = 'fixed';
            particle.style.left = x + 'px';
            particle.style.top = y + 'px';
            particle.style.width = '8px';
            particle.style.height = '8px';
            particle.style.background = ['#00d4ff', '#ff006e', '#7c3aed'][Math.floor(Math.random() * 3)];
            particle.style.borderRadius = '50%';
            particle.style.pointerEvents = 'none';
            particle.style.zIndex = '999';
            document.body.appendChild(particle);

            const angle = (Math.PI * 2 * i) / 8;
            const distance = 100;
            const tx = Math.cos(angle) * distance;
            const ty = Math.sin(angle) * distance;

            gsap.to(particle, {
                x: tx,
                y: ty,
                opacity: 0,
                duration: 0.6,
                ease: 'power2.out',
                onComplete: () => {
                    particle.remove();
                }
            });
        }
    }

    // Show loading animation
    showLoader() {
        const loader = document.getElementById('loading-overlay');
        if (!loader) return;

        gsap.to(loader, {
            opacity: 1,
            duration: 0.3,
            visibility: 'visible'
        });

        loader.classList.add('active');
    }

    // Hide loading animation
    hideLoader() {
        const loader = document.getElementById('loading-overlay');
        if (!loader) return;

        gsap.to(loader, {
            opacity: 0,
            duration: 0.3,
            visibility: 'hidden'
        });

        loader.classList.remove('active');
    }

    // Show status message with animation
    showStatusMessage(message, type = 'info') {
        const statusEl = document.getElementById('status-message');
        if (!statusEl) return;

        statusEl.textContent = message;
        statusEl.className = `status-message ${type}`;

        gsap.fromTo(statusEl,
            { opacity: 0, y: -10 },
            { opacity: 1, y: 0, duration: 0.3, ease: 'back.out' }
        );

        // Auto hide after 3 seconds
        if (type !== 'error') {
            setTimeout(() => {
                gsap.to(statusEl, {
                    opacity: 0,
                    y: -10,
                    duration: 0.3,
                    ease: 'back.in'
                });
            }, 3000);
        }
    }

    // Shake animation (for errors)
    shakeElement(element) {
        gsap.to(element, {
            x: -5,
            duration: 0.1,
            repeat: 5,
            yoyo: true,
            ease: 'power2.out'
        });
    }

    // Pulse animation
    pulseElement(element) {
        gsap.to(element, {
            scale: 1.05,
            duration: 0.2,
            yoyo: true,
            repeat: 2,
            ease: 'power2.out'
        });
    }

    // Glow effect
    glowElement(element) {
        gsap.to(element, {
            boxShadow: '0 0 30px rgba(0, 212, 255, 0.5)',
            duration: 0.4,
            ease: 'power2.out'
        });
    }

    // Show modal with animation
    showModal(modalId) {
        const modal = document.getElementById(modalId);
        if (!modal) return;

        modal.classList.add('active');

        const content = modal.querySelector('.modal-content') || modal.querySelector('.alert-content');
        if (content) {
            gsap.from(content, {
                scale: 0.8,
                opacity: 0,
                duration: 0.3,
                ease: 'back.out'
            });
        }
    }

    // Hide modal with animation
    hideModal(modalId) {
        const modal = document.getElementById(modalId);
        if (!modal) return;

        modal.classList.remove('active');
    }

    // Animate text entrance
    animateTextEntrance(selector) {
        const elements = document.querySelectorAll(selector);
        elements.forEach((el, index) => {
            gsap.from(el, {
                opacity: 0,
                y: 10,
                duration: 0.4,
                delay: index * 0.05,
                ease: 'back.out'
            });
        });
    }

    // Gradient animation for text
    animateGradientText(element) {
        gsap.to(element, {
            backgroundPosition: '200% 0',
            duration: 3,
            repeat: -1,
            ease: 'linear'
        });
    }

    // Success checkmark animation
    animateSuccess(element) {
        const html = element.innerHTML;
        element.innerHTML = '✓';

        gsap.from(element, {
            scale: 0,
            rotation: -180,
            opacity: 0,
            duration: 0.5,
            ease: 'back.out'
        });

        setTimeout(() => {
            element.innerHTML = html;
        }, 3000);
    }

    // Stagger animation for list items
    staggerAnimation(selector, staggerTime = 0.1) {
        const elements = document.querySelectorAll(selector);
        gsap.to(elements, {
            opacity: 1,
            y: 0,
            duration: 0.4,
            stagger: staggerTime,
            ease: 'back.out'
        });
    }
}

// Initialize animations when DOM is ready
let animController;
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => {
        animController = new AnimationController();
        animController.animateCardEntrance();
        animController.animateStats();
    });
} else {
    animController = new AnimationController();
    animController.animateCardEntrance();
    animController.animateStats();
}
