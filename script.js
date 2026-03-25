/* =============================================
   VIRAT'S CAFE — JAVASCRIPT
   ============================================= */

'use strict';

// =============================================
// BACKEND API BASE URL
// =============================================
const API_BASE = 'http://localhost:5000/api';

// =============================================
// LOADER
// =============================================
window.addEventListener('load', () => {
  setTimeout(() => {
    document.getElementById('loader').classList.add('hidden');
    document.body.style.overflow = '';
  }, 1800);
});
document.body.style.overflow = 'hidden';

// =============================================
// PARTICLES — Hero Background Floating Dots
// =============================================
function createParticles() {
  const container = document.getElementById('particles');
  const colors = ['#c87941', '#d4a843', '#f0c060', '#e8934d', '#ffffff'];
  for (let i = 0; i < 30; i++) {
    const p = document.createElement('div');
    p.classList.add('particle');
    const size = Math.random() * 8 + 3;
    const color = colors[Math.floor(Math.random() * colors.length)];
    p.style.cssText = `
      width: ${size}px;
      height: ${size}px;
      left: ${Math.random() * 100}%;
      background: ${color};
      animation-duration: ${Math.random() * 12 + 8}s;
      animation-delay: -${Math.random() * 12}s;
    `;
    container.appendChild(p);
  }
}
createParticles();

// =============================================
// NAVBAR — Scroll & Mobile Toggle
// =============================================
const navbar   = document.getElementById('navbar');
const hamburger = document.getElementById('hamburger');
const navLinks = document.getElementById('navLinks');

window.addEventListener('scroll', () => {
  navbar.classList.toggle('scrolled', window.scrollY > 60);
  document.getElementById('backTop').classList.toggle('visible', window.scrollY > 400);
});

hamburger.addEventListener('click', () => {
  hamburger.classList.toggle('open');
  navLinks.classList.toggle('open');
});

// Close mobile nav on link click
navLinks.querySelectorAll('.nav-link').forEach(link => {
  link.addEventListener('click', () => {
    hamburger.classList.remove('open');
    navLinks.classList.remove('open');
  });
});

// Active nav link on scroll
const sections = document.querySelectorAll('section[id]');
const observerNav = new IntersectionObserver(entries => {
  entries.forEach(entry => {
    if (entry.isIntersecting) {
      document.querySelectorAll('.nav-link').forEach(l => l.classList.remove('active'));
      const active = document.querySelector(`.nav-link[href="#${entry.target.id}"]`);
      if (active) active.classList.add('active');
    }
  });
}, { threshold: 0.45 });
sections.forEach(s => observerNav.observe(s));

// =============================================
// COUNTER ANIMATION — Hero Stats
// =============================================
function animateCounter(el) {
  const target = parseInt(el.getAttribute('data-target'));
  const duration = 2000;
  const start = performance.now();
  const update = (now) => {
    const elapsed = now - start;
    const progress = Math.min(elapsed / duration, 1);
    const ease = 1 - Math.pow(1 - progress, 3);
    el.textContent = Math.floor(ease * target);
    if (progress < 1) requestAnimationFrame(update);
    else el.textContent = target;
  };
  requestAnimationFrame(update);
}

const counterObserver = new IntersectionObserver(entries => {
  entries.forEach(entry => {
    if (entry.isIntersecting) {
      entry.target.querySelectorAll('.stat-num').forEach(animateCounter);
      counterObserver.unobserve(entry.target);
    }
  });
}, { threshold: 0.5 });
const heroEl = document.getElementById('home');
if (heroEl) counterObserver.observe(heroEl);

// =============================================
// MENU TABS — Filter with Animation
// =============================================
const tabBtns  = document.querySelectorAll('.tab-btn');
const menuCards = document.querySelectorAll('.menu-card-3d');

tabBtns.forEach(btn => {
  btn.addEventListener('click', () => {
    tabBtns.forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    const cat = btn.getAttribute('data-cat');

    menuCards.forEach((card, i) => {
      if (card.getAttribute('data-cat') === cat) {
        card.style.display = 'block';
        card.style.opacity = '0';
        card.style.transform = 'translateY(30px) scale(0.95)';
        setTimeout(() => {
          card.style.transition = 'opacity 0.4s ease, transform 0.4s ease';
          card.style.opacity = '1';
          card.style.transform = 'translateY(0) scale(1)';
        }, i * 60);
      } else {
        card.style.display = 'none';
      }
    });
  });
});

// =============================================
// 3D CARD TILT EFFECT — Mouse Tracking
// =============================================
function apply3DTilt(cards) {
  cards.forEach(card => {
    const inner = card.querySelector('.card-inner');

    card.addEventListener('mousemove', (e) => {
      const rect = card.getBoundingClientRect();
      const x = e.clientX - rect.left;
      const y = e.clientY - rect.top;
      const cx = rect.width / 2;
      const cy = rect.height / 2;
      const rotateX = ((y - cy) / cy) * -12;
      const rotateY = ((x - cx) / cx) * 12;

      inner.style.transform = `
        perspective(1200px)
        rotateX(${rotateX}deg)
        rotateY(${rotateY}deg)
        translateZ(20px)
        scale3d(1.03,1.03,1.03)
      `;
      inner.style.transition = 'transform 0.1s linear';

      // Dynamic shadow
      const shadowX = (rotateY / 12) * 20;
      const shadowY = (-rotateX / 12) * 20;
      inner.style.boxShadow = `
        ${shadowX}px ${shadowY}px 50px rgba(74,44,23,0.28),
        0 20px 60px rgba(74,44,23,0.15)
      `;

      // Sheen effect
      const sheenEl = inner.querySelector('.card-sheen');
      if (sheenEl) {
        const sheenX = (x / rect.width) * 100;
        const sheenY = (y / rect.height) * 100;
        sheenEl.style.background = `radial-gradient(circle at ${sheenX}% ${sheenY}%, rgba(255,255,255,0.18) 0%, transparent 60%)`;
        sheenEl.style.opacity = '1';
      }
    });

    card.addEventListener('mouseleave', () => {
      inner.style.transform = 'perspective(1200px) rotateX(0) rotateY(0) translateZ(0) scale3d(1,1,1)';
      inner.style.transition = 'transform 0.6s cubic-bezier(0.23,1,0.32,1), box-shadow 0.5s ease';
      inner.style.boxShadow = '0 10px 40px rgba(74,44,23,0.15)';

      const sheenEl = inner.querySelector('.card-sheen');
      if (sheenEl) sheenEl.style.opacity = '0';
    });
  });
}

// Add sheen div to each card
menuCards.forEach(card => {
  const sheen = document.createElement('div');
  sheen.classList.add('card-sheen');
  sheen.style.cssText = `
    position:absolute; inset:0; border-radius:16px;
    pointer-events:none; opacity:0;
    transition: opacity 0.3s;
    z-index:10;
  `;
  const inner = card.querySelector('.card-inner');
  if (inner) inner.appendChild(sheen);
});

apply3DTilt(menuCards);

// =============================================
// SPECIALS CARDS — Tilt Effect
// =============================================
document.querySelectorAll('.special-card').forEach(card => {
  card.addEventListener('mousemove', (e) => {
    const rect = card.getBoundingClientRect();
    const x = (e.clientX - rect.left) / rect.width - 0.5;
    const y = (e.clientY - rect.top)  / rect.height - 0.5;
    card.style.transform = `
      translateY(-12px) scale(1.02)
      rotateX(${-y * 8}deg)
      rotateY(${x * 8}deg)
    `;
  });
  card.addEventListener('mouseleave', () => {
    const isFeatured = card.classList.contains('special-featured');
    card.style.transform = isFeatured ? 'scale(1.04)' : '';
    card.style.transition = 'transform 0.5s cubic-bezier(0.23,1,0.32,1)';
  });
});

// =============================================
// GALLERY — Zoom on Hover (already CSS, JS adds lightbox hint)
// =============================================
document.querySelectorAll('.gallery-item').forEach(item => {
  item.addEventListener('click', () => {
    item.style.zIndex = '10';
    setTimeout(() => { item.style.zIndex = ''; }, 600);
  });
});

// =============================================
// SCROLL REVEAL ANIMATION
// =============================================
const fadeEls = document.querySelectorAll(
  '.about-grid > *, .info-card, .section-title, .section-sub, .section-tag, .special-card, .testimonial-card, .footer-links-group'
);
fadeEls.forEach(el => el.classList.add('fade-in'));

const fadeObserver = new IntersectionObserver(entries => {
  entries.forEach((entry, i) => {
    if (entry.isIntersecting) {
      setTimeout(() => {
        entry.target.classList.add('visible');
      }, 80);
      fadeObserver.unobserve(entry.target);
    }
  });
}, { threshold: 0.12 });
fadeEls.forEach(el => fadeObserver.observe(el));

// =============================================
// CART — In-memory cart + Toast
// =============================================
let toastTimer;
let cart = [];

function showToast(msg, duration = 3000) {
  const toast = document.getElementById('cartToast');
  const msgEl = document.getElementById('cartToastMsg');
  msgEl.textContent = msg;
  toast.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toast.classList.remove('show'), duration);
}

function addToCart(name, price) {
  const existing = cart.find(i => i.name === name);
  if (existing) {
    existing.quantity += 1;
  } else {
    cart.push({ name, price, quantity: 1 });
  }
  showToast(`"${name}" added — ₹${price}`);
}
window.addToCart = addToCart;

// =============================================
// CONTACT / RESERVATION FORM  →  Backend API
// =============================================
const contactForm = document.getElementById('contactForm');
contactForm.addEventListener('submit', async (e) => {
  e.preventDefault();
  const btn      = document.getElementById('submitBtn');
  const origText = btn.textContent;

  // Collect form values
  const payload = {
    full_name:        document.getElementById('name').value.trim(),
    email:            document.getElementById('email').value.trim(),
    phone:            document.getElementById('phone').value.trim(),
    guests:           document.getElementById('guests').value.trim(),
    preferred_date:   document.getElementById('date').value,
    special_requests: document.getElementById('message').value.trim(),
  };

  // Basic client-side check
  if (!payload.full_name || !payload.email) {
    showToast('⚠️ Please enter your name and email.');
    return;
  }

  btn.textContent  = '⏳ Sending...';
  btn.disabled     = true;

  try {
    const res  = await fetch(`${API_BASE}/reservations`, {
      method:  'POST',
      headers: { 'Content-Type': 'application/json' },
      body:    JSON.stringify(payload),
    });
    const json = await res.json();

    if (res.ok && json.success) {
      btn.textContent   = '✅ Reservation Confirmed!';
      btn.style.background = 'linear-gradient(135deg, #10b981, #059669)';
      showToast('🎉 Your table has been reserved!', 5000);
      contactForm.reset();
      setTimeout(() => {
        btn.textContent      = origText;
        btn.style.background = '';
        btn.disabled         = false;
      }, 4000);
    } else {
      throw new Error(json.error || 'Reservation failed');
    }
  } catch (err) {
    console.error('Reservation error:', err);
    showToast(`❌ ${err.message}`, 5000);
    btn.textContent  = origText;
    btn.style.background = '';
    btn.disabled     = false;
  }
});

// =============================================
// BACK TO TOP
// =============================================
document.getElementById('backTop').addEventListener('click', () => {
  window.scrollTo({ top: 0, behavior: 'smooth' });
});

// =============================================
// TESTIMONIAL DOTS (decorative)
// =============================================
const testimonialCards = document.querySelectorAll('.testimonial-card');
const dotsContainer = document.getElementById('testimonialDots');
testimonialCards.forEach((_, i) => {
  const dot = document.createElement('div');
  dot.classList.add('testimonial-dot');
  if (i === 0) dot.classList.add('active');
  dot.addEventListener('click', () => {
    dotsContainer.querySelectorAll('.testimonial-dot').forEach(d => d.classList.remove('active'));
    dot.classList.add('active');
  });
  dotsContainer.appendChild(dot);
});

// Auto-cycle dots
let currentDot = 0;
setInterval(() => {
  const dots = document.querySelectorAll('.testimonial-dot');
  if (!dots.length) return;
  dots[currentDot].classList.remove('active');
  currentDot = (currentDot + 1) % dots.length;
  dots[currentDot].classList.add('active');
}, 3500);

// =============================================
// SMOOTH-SCROLL for nav links
// =============================================
document.querySelectorAll('a[href^="#"]').forEach(link => {
  link.addEventListener('click', (e) => {
    const target = document.querySelector(link.getAttribute('href'));
    if (target) {
      e.preventDefault();
      target.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  });
});

// =============================================
// MENU CARDS — initial visibility (show coffee)
// =============================================
menuCards.forEach(card => {
  if (card.getAttribute('data-cat') !== 'coffee') {
    card.style.display = 'none';
  }
});

console.log('☕ Virat\'s Cafe — JavaScript Loaded Successfully!');
