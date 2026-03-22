/* ══════════════════════════════════════════════════════════════
   StockAI — Shared JavaScript
   Common utilities used across all pages
   ══════════════════════════════════════════════════════════════ */

const API = 'http://localhost:8000';
let refreshTimer = 300; // 5 minutes in seconds

// ── Lucide Icon Initialization ──
function initIcons() {
  if (window.lucide) {
    window.lucide.createIcons();
  }
}

// ── Sidebar active-link highlight ──
(function highlightNav() {
  const page = location.pathname.split('/').pop() || 'index.html';
  const map = {
    'index.html':      'nav-dashboard',
    'market.html':     'nav-market',
    'analytics.html':  'nav-analytics',
    'alerts.html':     'nav-alerts',
    'howitworks.html': 'nav-howitworks',
    'about.html':      'nav-about',
  };
  const id = map[page];
  if (id) {
    const el = document.getElementById(id);
    if (el) el.classList.add('active');
  }
})();

// ── Dynamic Clock & Refresh Timer ──
function updateClock() {
  const timeEl = document.getElementById('sb-time');
  const timerEl = document.getElementById('refresh-timer');
  
  const now = new Date();
  if (timeEl) timeEl.textContent = now.toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit', second: '2-digit' });
  
  if (timerEl) {
    const mins = Math.floor(refreshTimer / 60);
    const secs = refreshTimer % 60;
    timerEl.textContent = `${mins}:${secs.toString().padStart(2, '0')}`;
    
    if (refreshTimer <= 0) {
      refreshTimer = 300;
      if (typeof loadStocks === 'function') loadStocks();
      if (typeof loadMarket === 'function') loadMarket();
      if (typeof loadAnalytics === 'function') loadAnalytics();
    } else {
      refreshTimer--;
    }
  }
}

setInterval(updateClock, 1000);
updateClock();

// ── Shared fetch helper ──
async function fetchStocks() {
  BackendManager.start();
  try {
    // Add simulated latency for "wow" effect of the animation
    await new Promise(r => setTimeout(r, 800));
    const res = await fetch(`${API}/api/stocks`);
    if (!res.ok) throw new Error('API error');
    return await res.json();
  } catch (err) {
    console.error('Fetch error:', err);
    throw err;
  } finally {
    BackendManager.stop();
  }
}

// ── Neural Animation Engine ──
class NeuralAnimation {
  constructor(canvas) {
    this.canvas = canvas;
    this.ctx = canvas.getContext('2d');
    this.nodes = [];
    this.connections = [];
    this.active = false;
    this.resize();
    window.addEventListener('resize', () => this.resize());
  }

  resize() {
    this.canvas.width = window.innerWidth;
    this.canvas.height = window.innerHeight;
  }

  init() {
    this.nodes = [];
    for (let i = 0; i < 40; i++) {
      this.nodes.push({
        x: Math.random() * this.canvas.width,
        y: Math.random() * this.canvas.height,
        vx: (Math.random() - 0.5) * 1.5,
        vy: (Math.random() - 0.5) * 1.5,
        r: Math.random() * 2 + 1
      });
    }
  }

  start() {
    if (this.active) return;
    this.active = true;
    this.init();
    this.animate();
  }

  stop() {
    this.active = false;
  }

  animate() {
    if (!this.active) return;
    this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
    
    // Draw lines
    this.ctx.strokeStyle = 'rgba(99, 102, 241, 0.15)';
    this.ctx.lineWidth = 1;
    for (let i = 0; i < this.nodes.length; i++) {
      for (let j = i + 1; j < this.nodes.length; j++) {
        const dx = this.nodes[i].x - this.nodes[j].x;
        const dy = this.nodes[i].y - this.nodes[j].y;
        const dist = Math.sqrt(dx * dx + dy * dy);
        if (dist < 150) {
          this.ctx.beginPath();
          this.ctx.moveTo(this.nodes[i].x, this.nodes[i].y);
          this.ctx.lineTo(this.nodes[j].x, this.nodes[j].y);
          this.ctx.stroke();
        }
      }
    }

    // Draw nodes
    this.ctx.fillStyle = 'rgba(99, 102, 241, 0.5)';
    this.nodes.forEach(n => {
      n.x += n.vx;
      n.y += n.vy;
      if (n.x < 0 || n.x > this.canvas.width) n.vx *= -1;
      if (n.y < 0 || n.y > this.canvas.height) n.vy *= -1;
      
      this.ctx.beginPath();
      this.ctx.arc(n.x, n.y, n.r, 0, Math.PI * 2);
      this.ctx.fill();
    });

    requestAnimationFrame(() => this.animate());
  }
}

// ── Global Backend Manager ──
const BackendManager = {
  loader: null,
  animation: null,
  activeRequests: 0,

  init() {
    this.loader = document.getElementById('backend-loader');
    const canvas = document.querySelector('.neural-canvas');
    if (canvas) this.animation = new NeuralAnimation(canvas);
  },

  start() {
    this.activeRequests++;
    if (this.loader) {
      this.loader.classList.add('active');
      const pill = document.querySelector('.status-pill');
      if (pill) pill.classList.add('syncing');
      if (this.animation) this.animation.start();
    }
  },

  stop() {
    this.activeRequests--;
    if (this.activeRequests <= 0) {
      this.activeRequests = 0;
      setTimeout(() => {
        if (this.activeRequests === 0 && this.loader) {
          this.loader.classList.remove('active');
          const pill = document.querySelector('.status-pill');
          if (pill) pill.classList.remove('syncing');
          if (this.animation) this.animation.stop();
        }
      }, 500); // Small cooldown for smoother transitions
    }
  }
};

// Global initialization
window.addEventListener('DOMContentLoaded', () => {
  initIcons();
  BackendManager.init();
});
