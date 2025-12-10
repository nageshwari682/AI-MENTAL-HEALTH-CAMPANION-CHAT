/* ================================================
   LESSONS PAGE - LEARNING FORMAT INTERACTION
   Handle audio guides, micro lessons, and selection
   ================================================ */

(function() {
  'use strict';

  // ===== DOM ELEMENTS =====
  const cards = document.querySelectorAll('[data-format]');
  const toggleExpandBtns = document.querySelectorAll('.toggle-expand');
  const selectMicroBtn = document.querySelector('.select-micro');
  
  // Find all format select buttons
  const videoBtn = Array.from(document.querySelectorAll('button')).find(btn => 
    btn.getAttribute('aria-label')?.includes('Video Guide')
  );
  const audioBtn = Array.from(document.querySelectorAll('button')).find(btn => 
    btn.getAttribute('aria-label')?.includes('Audio Guide')
  );

  // ===== VIDEO GUIDE HANDLER =====
  if (videoBtn) {
    videoBtn.addEventListener('click', function(e) {
      // Link will handle navigation, no need for custom handler
      e.preventDefault();
      window.open('https://www.youtube.com/results?search_query=mental+health+exercises+meditation', '_blank');
    });
  }

  // ===== AUDIO GUIDE HANDLER =====
  if (audioBtn) {
    audioBtn.addEventListener('click', function(e) {
      e.preventDefault();
      handleAudioSelect();
    });
  }

  function handleAudioSelect() {
    // Show notification with music platform options
    showNotification('Audio Guide & Music - Choose your preferred music platform', 'info');
  }

  // ===== MICRO LESSONS TOGGLE =====
  toggleExpandBtns.forEach(btn => {
    btn.addEventListener('click', function(e) {
      e.preventDefault();
      const controlsId = this.getAttribute('aria-controls');
      const list = document.getElementById(controlsId);
      const isExpanded = this.getAttribute('aria-expanded') === 'true';

      if (list) {
        list.hidden = isExpanded;
        this.setAttribute('aria-expanded', !isExpanded);
        this.textContent = isExpanded ? 'Show Categories' : 'Hide Categories';
      }
    });
  });

  // ===== SELECT MICRO LESSONS =====
  if (selectMicroBtn) {
    selectMicroBtn.addEventListener('click', function(e) {
      e.preventDefault();
      showNotification('Micro Lessons & Resources - Explore mental health content', 'info');
    });
  }

  // ===== CARD SELECTION & HIGHLIGHT =====
  cards.forEach(card => {
    card.addEventListener('click', function(e) {
      // Only highlight on card click, not button click
      if (e.target.closest('button')) return;

      const format = this.getAttribute('data-format');
      const isPressed = this.getAttribute('aria-pressed') === 'true';

      // Toggle pressed state
      this.setAttribute('aria-pressed', !isPressed);

      // Visual feedback
      if (!isPressed) {
        this.style.borderColor = 'var(--primary, #e8a5d8)';
        this.style.backgroundColor = 'rgba(232, 165, 216, 0.05)';
      } else {
        this.style.borderColor = '';
        this.style.backgroundColor = '';
      }
    });

    // Also handle keyboard selection (Enter/Space)
    card.addEventListener('keydown', function(e) {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        const isPressed = this.getAttribute('aria-pressed') === 'true';
        this.setAttribute('aria-pressed', !isPressed);
        if (!isPressed) {
          this.style.borderColor = 'var(--primary, #e8a5d8)';
          this.style.backgroundColor = 'rgba(232, 165, 216, 0.05)';
        } else {
          this.style.borderColor = '';
          this.style.backgroundColor = '';
        }
      }
    });
  });

  // ===== NOTIFICATION SYSTEM =====
  function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.setAttribute('role', 'alert');
    notification.setAttribute('aria-live', 'polite');
    notification.className = `notification notification-${type}`;
    notification.textContent = message;
    notification.style.cssText = `
      position: fixed;
      top: 20px;
      right: 20px;
      padding: 12px 20px;
      border-radius: 8px;
      background: ${type === 'success' ? '#4caf50' : type === 'error' ? '#f44336' : '#2196F3'};
      color: white;
      font-weight: 500;
      z-index: 9999;
      animation: slideIn 0.3s ease;
      box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    `;

    document.body.appendChild(notification);
    
    setTimeout(() => {
      notification.style.animation = 'slideOut 0.3s ease';
      setTimeout(() => notification.remove(), 300);
    }, 3000);
  }

  // ===== CSS ANIMATIONS (injected into page) =====
  const style = document.createElement('style');
  style.textContent = `
    @keyframes slideIn {
      from {
        opacity: 0;
        transform: translateX(100%);
      }
      to {
        opacity: 1;
        transform: translateX(0);
      }
    }

    @keyframes slideOut {
      from {
        opacity: 1;
        transform: translateX(0);
      }
      to {
        opacity: 0;
        transform: translateX(100%);
      }
    }

    .card-soft {
      transition: all 0.2s ease;
      cursor: pointer;
    }

    .card-soft:hover {
      transform: translateY(-2px);
      box-shadow: 0 8px 16px rgba(0,0,0,0.1);
    }

    button:focus {
      outline: 2px solid #2196F3;
      outline-offset: 2px;
    }
  `;
  document.head.appendChild(style);

  // ===== LOG INITIALIZATION =====
  console.log('Lessons page interactive features loaded');

})();
