/**
 * Phone Spare Parts Price Finder - Main JavaScript
 */

(function () {
  'use strict';

  // ============================================================
  // CSRF Token Helper
  // ============================================================

  function getCookie(name) {
    var cookies = document.cookie.split(';');
    for (var i = 0; i < cookies.length; i++) {
      var cookie = cookies[i].trim();
      if (cookie.substring(0, name.length + 1) === name + '=') {
        return decodeURIComponent(cookie.substring(name.length + 1));
      }
    }
    return null;
  }

  function getCSRFToken() {
    var token = getCookie('csrftoken');
    if (!token) {
      var meta = document.querySelector('meta[name="csrf-token"]');
      if (meta) {
        token = meta.getAttribute('content');
      }
    }
    return token || '';
  }

  // ============================================================
  // Toast / Notification System
  // ============================================================

  function showNotification(message, type) {
    type = type || 'info';

    var container = document.getElementById('toast-container');
    if (!container) {
      container = document.createElement('div');
      container.id = 'toast-container';
      container.style.cssText =
        'position:fixed;top:20px;right:20px;z-index:10000;display:flex;flex-direction:column;gap:10px;pointer-events:none;';
      document.body.appendChild(container);
    }

    var toast = document.createElement('div');
    toast.className = 'toast toast-' + type;
    toast.style.cssText =
      'pointer-events:auto;padding:14px 24px;border-radius:8px;color:#fff;font-size:14px;font-weight:500;' +
      'box-shadow:0 4px 14px rgba(0,0,0,.25);opacity:0;transform:translateX(40px);transition:all .35s ease;max-width:360px;' +
      'display:flex;align-items:center;gap:10px;cursor:pointer;';

    if (type === 'success') {
      toast.style.background = '#16a34a';
    } else if (type === 'error') {
      toast.style.background = '#dc2626';
    } else {
      toast.style.background = '#2563eb';
    }

    var icon = document.createElement('span');
    icon.className = 'toast-icon';
    icon.style.cssText = 'font-size:18px;line-height:1;';

    if (type === 'success') {
      icon.textContent = '\u2713';
    } else if (type === 'error') {
      icon.textContent = '\u2717';
    } else {
      icon.textContent = '\u2139';
    }

    var text = document.createElement('span');
    text.textContent = message;

    toast.appendChild(icon);
    toast.appendChild(text);

    toast.addEventListener('click', function () {
      dismissToast(toast);
    });

    container.appendChild(toast);

    requestAnimationFrame(function () {
      requestAnimationFrame(function () {
        toast.style.opacity = '1';
        toast.style.transform = 'translateX(0)';
      });
    });

    setTimeout(function () {
      dismissToast(toast);
    }, 3000);
  }

  function dismissToast(toast) {
    if (toast._dismissing) return;
    toast._dismissing = true;
    toast.style.opacity = '0';
    toast.style.transform = 'translateX(40px)';
    setTimeout(function () {
      if (toast.parentNode) {
        toast.parentNode.removeChild(toast);
      }
    }, 350);
  }

  // ============================================================
  // Loading States
  // ============================================================

  function showLoader() {
    var overlay = document.getElementById('global-loader');
    if (!overlay) {
      overlay = document.createElement('div');
      overlay.id = 'global-loader';
      overlay.style.cssText =
        'position:fixed;inset:0;background:rgba(255,255,255,.6);z-index:9999;display:flex;align-items:center;' +
        'justify-content:center;backdrop-filter:blur(2px);';
      overlay.innerHTML =
        '<div style="width:44px;height:44px;border:4px solid #e5e7eb;border-top-color:#2563eb;border-radius:50%;' +
        'animation:spin .7s linear infinite;"></div>';

      var style = document.createElement('style');
      style.textContent = '@keyframes spin{to{transform:rotate(360deg)}}';
      document.head.appendChild(style);

      document.body.appendChild(overlay);
    }
    overlay.style.display = 'flex';
  }

  function hideLoader() {
    var overlay = document.getElementById('global-loader');
    if (overlay) {
      overlay.style.display = 'none';
    }
  }

  // ============================================================
  // Number Formatting - TZS Currency
  // ============================================================

  function formatPrice(amount) {
    if (amount === null || amount === undefined || isNaN(amount)) {
      return 'TZS 0';
    }
    var num = Number(amount);
    var formatted = num.toLocaleString('en-US', {
      minimumFractionDigits: 0,
      maximumFractionDigits: 0,
    });
    return 'TZS ' + formatted;
  }

  // ============================================================
  // Mobile Hamburger Menu
  // ============================================================

  function initMobileMenu() {
    var toggle = document.querySelector('.hamburger-toggle');
    var nav = document.querySelector('.mobile-nav');
    if (!toggle || !nav) return;

    toggle.addEventListener('click', function (e) {
      e.stopPropagation();
      var isOpen = nav.classList.toggle('open');
      toggle.classList.toggle('active');
      toggle.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
    });

    document.addEventListener('click', function (e) {
      if (!nav.contains(e.target) && !toggle.contains(e.target)) {
        nav.classList.remove('open');
        toggle.classList.remove('active');
        toggle.setAttribute('aria-expanded', 'false');
      }
    });

    var links = nav.querySelectorAll('a');
    links.forEach(function (link) {
      link.addEventListener('click', function () {
        nav.classList.remove('open');
        toggle.classList.remove('active');
        toggle.setAttribute('aria-expanded', 'false');
      });
    });
  }

  // ============================================================
  // Search Functionality with Debounced Suggestions
  // ============================================================

  var searchTimeout = null;

  function debounce(fn, delay) {
    var timer = null;
    return function () {
      var context = this;
      var args = arguments;
      clearTimeout(timer);
      timer = setTimeout(function () {
        fn.apply(context, args);
      }, delay);
    };
  }

  function initSearch() {
    var searchInput = document.getElementById('search-input');
    var suggestionsDropdown = document.getElementById('suggestions-dropdown');
    if (!searchInput || !suggestionsDropdown) return;

    var fetchSuggestions = debounce(function (query) {
      if (query.length < 2) {
        closeSuggestions();
        return;
      }

      fetch('/api/suggestions/?q=' + encodeURIComponent(query))
        .then(function (response) {
          if (!response.ok) throw new Error('Network error');
          return response.json();
        })
        .then(function (data) {
          var items = data.suggestions || data.results || [];
          if (items.length === 0) {
            closeSuggestions();
            return;
          }
          renderSuggestions(items);
        })
        .catch(function () {
          closeSuggestions();
        });
    }, 300);

    searchInput.addEventListener('input', function () {
      var value = this.value.trim();
      fetchSuggestions(value);
    });

    searchInput.addEventListener('focus', function () {
      var value = this.value.trim();
      if (value.length >= 2) {
        fetchSuggestions(value);
      }
    });

    searchInput.addEventListener('keydown', function (e) {
      var items = suggestionsDropdown.querySelectorAll('.suggestion-item');
      var active = suggestionsDropdown.querySelector('.suggestion-item.active');
      var index = Array.prototype.indexOf.call(items, active);

      if (e.key === 'ArrowDown') {
        e.preventDefault();
        if (index < items.length - 1) {
          if (active) active.classList.remove('active');
          items[index + 1].classList.add('active');
        } else if (items.length > 0) {
          if (active) active.classList.remove('active');
          items[0].classList.add('active');
        }
      } else if (e.key === 'ArrowUp') {
        e.preventDefault();
        if (index > 0) {
          if (active) active.classList.remove('active');
          items[index - 1].classList.add('active');
        } else if (items.length > 0) {
          if (active) active.classList.remove('active');
          items[items.length - 1].classList.add('active');
        }
      } else if (e.key === 'Enter') {
        e.preventDefault();
        if (active && active.dataset.url) {
          window.location.href = active.dataset.url;
        } else {
          submitSearch();
        }
      } else if (e.key === 'Escape') {
        closeSuggestions();
      }
    });

    suggestionsDropdown.addEventListener('click', function (e) {
      var item = e.target.closest('.suggestion-item');
      if (item && item.dataset.url) {
        window.location.href = item.dataset.url;
      }
    });

    document.addEventListener('click', function (e) {
      if (!searchInput.contains(e.target) && !suggestionsDropdown.contains(e.target)) {
        closeSuggestions();
      }
    });

    var searchForm = searchInput.closest('form');
    if (searchForm) {
      searchForm.addEventListener('submit', function (e) {
        e.preventDefault();
        submitSearch();
      });
    }
  }

  function renderSuggestions(results) {
    var dropdown = document.getElementById('suggestions-dropdown');
    if (!dropdown) return;
    dropdown.innerHTML = '';

    results.forEach(function (item) {
      var div = document.createElement('div');
      div.className = 'suggestion-item';
      div.dataset.url = item.url || '#';

      var name = document.createElement('span');
      name.className = 'suggestion-name';
      name.textContent = item.name || item.title || '';

      var detail = document.createElement('span');
      detail.className = 'suggestion-detail';
      detail.textContent = item.detail || item.brand || '';

      div.appendChild(name);
      if (detail.textContent) {
        div.appendChild(detail);
      }

      dropdown.appendChild(div);
    });

    dropdown.style.display = 'block';
  }

  function closeSuggestions() {
    var dropdown = document.getElementById('suggestions-dropdown');
    if (dropdown) {
      dropdown.style.display = 'none';
      dropdown.innerHTML = '';
    }
  }

  function submitSearch() {
    var searchInput = document.getElementById('search-input');
    if (!searchInput) return;
    var query = searchInput.value.trim();
    if (query) {
      window.location.href = '/search/?q=' + encodeURIComponent(query);
    }
  }

  // ============================================================
  // Favorites Toggle
  // ============================================================

  function initFavorites() {
    document.addEventListener('click', function (e) {
      var heart = e.target.closest('.favorite-btn');
      if (!heart) return;
      e.preventDefault();

      var phoneId = heart.dataset.phoneId;
      if (!phoneId) return;

      var icon = heart.querySelector('i');
      var text = heart.querySelector('span');

      fetch('/favorite/' + phoneId + '/', {
        method: 'POST',
        headers: {
          'X-CSRFToken': getCSRFToken(),
          'X-Requested-With': 'XMLHttpRequest',
        },
      })
        .then(function (response) {
          if (!response.ok) throw new Error('Request failed');
          return response.json();
        })
        .then(function (data) {
          if (data.favorited) {
            heart.classList.add('active');
            if (icon) { icon.className = 'fas fa-heart'; }
            if (text) { text.textContent = 'Favorited'; }
            showNotification('Added to favorites', 'success');
          } else {
            heart.classList.remove('active');
            if (icon) { icon.className = 'far fa-heart'; }
            if (text) { text.textContent = 'Add to Favorites'; }
            showNotification('Removed from favorites', 'info');
          }
        })
        .catch(function () {
          showNotification('Could not update favorite. Please try again.', 'error');
        });
    });
  }

  // ============================================================
  // Admin CRUD Operations
  // ============================================================

  function initAdminCRUD() {
    initModals();
    initDeleteConfirmations();
    initFormSubmissions();
  }

  function initModals() {
    document.addEventListener('click', function (e) {
      var trigger = e.target.closest('[data-modal-open]');
      if (trigger) {
        e.preventDefault();
        var modalId = trigger.dataset.modalOpen;
        openModal(modalId);
      }

      var closer = e.target.closest('[data-modal-close]');
      if (closer) {
        e.preventDefault();
        var modal = closer.closest('.modal-overlay');
        if (modal) {
          closeModal(modal);
        }
      }

      if (e.target.classList.contains('modal-overlay')) {
        closeModal(e.target);
      }
    });

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') {
        var openModals = document.querySelectorAll('.modal-overlay.active');
        openModals.forEach(function (modal) {
          closeModal(modal);
        });
      }
    });
  }

  function openModal(modalId) {
    var modal = document.getElementById(modalId);
    if (!modal) return;
    modal.classList.add('active');
    document.body.style.overflow = 'hidden';

    var editBtn = modal.querySelector('[data-edit-id]');
    if (editBtn) {
      populateEditForm(modal);
    }

    var firstInput = modal.querySelector('input:not([type=hidden]), select, textarea');
    if (firstInput) {
      setTimeout(function () {
        firstInput.focus();
      }, 100);
    }
  }

  function closeModal(modal) {
    modal.classList.remove('active');
    document.body.style.overflow = '';
  }

  function populateEditForm(modal) {
    var form = modal.querySelector('form');
    if (!form) return;

    var fields = form.querySelectorAll('[data-field]');
    fields.forEach(function (field) {
      var fieldName = field.dataset.field;
      var sourceEl = modal.querySelector('[data-value-' + fieldName + ']');
      if (sourceEl) {
        field.value = sourceEl.dataset['value' + capitalize(fieldName)];
      }
    });
  }

  function capitalize(str) {
    return str.charAt(0).toUpperCase() + str.slice(1);
  }

  function initDeleteConfirmations() {
    document.addEventListener('click', function (e) {
      var deleteBtn = e.target.closest('[data-confirm-delete]');
      if (!deleteBtn) return;
      e.preventDefault();

      var name = deleteBtn.dataset.confirmDelete || 'this item';
      var url = deleteBtn.dataset.deleteUrl;

      if (!url) return;

      var confirmed = window.confirm('Are you sure you want to delete "' + name + '"? This action cannot be undone.');
      if (!confirmed) return;

      fetch(url, {
        method: 'DELETE',
        headers: {
          'X-CSRFToken': getCSRFToken(),
          'X-Requested-With': 'XMLHttpRequest',
        },
      })
        .then(function (response) {
          if (!response.ok) throw new Error('Delete failed');
          return response.json().catch(function () {
            return {};
          });
        })
        .then(function () {
          showNotification('Item deleted successfully', 'success');
          setTimeout(function () {
            window.location.reload();
          }, 800);
        })
        .catch(function () {
          showNotification('Failed to delete item. Please try again.', 'error');
        });
    });
  }

  function initFormSubmissions() {
    document.addEventListener('submit', function (e) {
      var form = e.target;
      if (!form.classList.contains('ajax-form') && !form.dataset.ajax) return;
      e.preventDefault();

      var submitBtn = form.querySelector('[type="submit"]');
      if (submitBtn) {
        submitBtn.disabled = true;
        submitBtn.dataset.originalText = submitBtn.textContent;
        submitBtn.textContent = 'Saving...';
      }

      var formData = new FormData(form);
      var url = form.action || window.location.href;
      var method = (form.method || 'POST').toUpperCase();

      fetch(url, {
        method: method,
        headers: {
          'X-CSRFToken': getCSRFToken(),
          'X-Requested-With': 'XMLHttpRequest',
        },
        body: formData,
      })
        .then(function (response) {
          if (!response.ok) {
            return response.json().then(function (data) {
              throw { status: response.status, data: data };
            });
          }
          return response.json().catch(function () {
            return { success: true };
          });
        })
        .then(function (data) {
          var message = data.message || data.success_message || 'Saved successfully';
          showNotification(message, 'success');

          var modal = form.closest('.modal-overlay');
          if (modal) {
            setTimeout(function () {
              closeModal(modal);
            }, 500);
          }

          setTimeout(function () {
            if (data.redirect) {
              window.location.href = data.redirect;
            } else if (form.dataset.reload) {
              window.location.reload();
            }
          }, 800);
        })
        .catch(function (error) {
          var msg = 'An error occurred. Please try again.';
          if (error && error.data) {
            var errors = error.data.errors || error.data;
            if (typeof errors === 'object') {
              var firstKey = Object.keys(errors)[0];
              if (firstKey) {
                var val = errors[firstKey];
                msg = Array.isArray(val) ? val[0] : val;
              }
            } else if (typeof errors === 'string') {
              msg = errors;
            }
          }
          showNotification(msg, 'error');
        })
        .finally(function () {
          if (submitBtn) {
            submitBtn.disabled = false;
            submitBtn.textContent = submitBtn.dataset.originalText || 'Save';
          }
        });
    });
  }

  // ============================================================
  // Smooth Scroll Animations (IntersectionObserver)
  // ============================================================

  function initScrollAnimations() {
    if (!('IntersectionObserver' in window)) {
      var elements = document.querySelectorAll('.fade-in-on-scroll');
      elements.forEach(function (el) {
        el.classList.add('visible');
      });
      return;
    }

    var observer = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add('visible');
            observer.unobserve(entry.target);
          }
        });
      },
      {
        threshold: 0.1,
        rootMargin: '0px 0px -40px 0px',
      }
    );

    var elements = document.querySelectorAll('.fade-in-on-scroll');
    elements.forEach(function (el) {
      observer.observe(el);
    });
  }

  // ============================================================
  // Dark Mode Toggle
  // ============================================================

  function initDarkMode() {
    var toggle = document.getElementById('dark-mode-toggle');
    if (!toggle) return;

    var stored = localStorage.getItem('darkMode');
    if (stored === 'true') {
      document.body.classList.add('dark-mode');
      toggle.checked = true;
    } else if (stored === null) {
      if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {
        document.body.classList.add('dark-mode');
        toggle.checked = true;
      }
    }

    toggle.addEventListener('change', function () {
      if (this.checked) {
        document.body.classList.add('dark-mode');
        localStorage.setItem('darkMode', 'true');
      } else {
        document.body.classList.remove('dark-mode');
        localStorage.setItem('darkMode', 'false');
      }
    });
  }

  // ============================================================
  // Search Results Filtering by Brand
  // ============================================================

  function initBrandFilter() {
    var brandFilter = document.getElementById('brand-filter');
    if (!brandFilter) return;

    brandFilter.addEventListener('change', function () {
      var selectedBrand = this.value.toLowerCase();
      var items = document.querySelectorAll('[data-brand]');

      items.forEach(function (item) {
        var brand = (item.dataset.brand || '').toLowerCase();
        if (!selectedBrand || brand === selectedBrand) {
          item.style.display = '';
          item.classList.remove('hidden');
        } else {
          item.style.display = 'none';
          item.classList.add('hidden');
        }
      });

      var visibleCount = document.querySelectorAll('[data-brand]:not(.hidden)').length;
      var noResults = document.getElementById('no-results-message');
      if (noResults) {
        noResults.style.display = visibleCount === 0 ? 'block' : 'none';
      }

      updateResultsCount(visibleCount);
    });
  }

  function updateResultsCount(count) {
    var counter = document.getElementById('results-count');
    if (counter) {
      counter.textContent = count + ' result' + (count !== 1 ? 's' : '') + ' found';
    }
  }

  // ============================================================
  // Phone Details Page: Parts Table Sorting by Price
  // ============================================================

  function initPartsTableSort() {
    var table = document.getElementById('parts-table');
    if (!table) return;

    var headers = table.querySelectorAll('th[data-sort]');
    headers.forEach(function (header) {
      header.style.cursor = 'pointer';
      header.title = 'Click to sort by ' + header.textContent;

      var arrow = document.createElement('span');
      arrow.className = 'sort-arrow';
      arrow.style.cssText = 'margin-left:6px;font-size:12px;opacity:.4;';
      arrow.textContent = '\u2195';
      header.appendChild(arrow);

      header.addEventListener('click', function () {
        var sortBy = this.dataset.sort;
        var tbody = table.querySelector('tbody');
        var rows = Array.prototype.slice.call(tbody.querySelectorAll('tr'));

        var currentDir = this.dataset.sortDir || 'none';
        var newDir = currentDir === 'asc' ? 'desc' : 'asc';
        this.dataset.sortDir = newDir;

        headers.forEach(function (h) {
          if (h !== header) {
            h.dataset.sortDir = 'none';
            var sa = h.querySelector('.sort-arrow');
            if (sa) sa.textContent = '\u2195';
          }
        });

        rows.sort(function (a, b) {
          var valA = parseFloat(a.querySelector('[data-sort-value="' + sortBy + '"]').dataset.sortValue) || 0;
          var valB = parseFloat(b.querySelector('[data-sort-value="' + sortBy + '"]').dataset.sortValue) || 0;
          if (newDir === 'asc') {
            return valA - valB;
          } else {
            return valB - valA;
          }
        });

        rows.forEach(function (row) {
          tbody.appendChild(row);
        });

        arrow.textContent = newDir === 'asc' ? '\u25B2' : '\u25BC';
        arrow.style.opacity = '1';
      });
    });
  }

  // ============================================================
  // Form Validation Helpers
  // ============================================================

  function validateField(field) {
    var value = field.value.trim();
    var type = field.type || field.dataset.type;
    var name = field.name || field.dataset.label || 'This field';
    var errors = [];

    if (field.required && !value) {
      errors.push(name + ' is required.');
    }

    if (value && type === 'email') {
      var emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
      if (!emailPattern.test(value)) {
        errors.push('Please enter a valid email address.');
      }
    }

    if (value && type === 'url') {
      try {
        new URL(value);
      } catch (_) {
        errors.push('Please enter a valid URL.');
      }
    }

    if (value && field.dataset.minlength) {
      var minLen = parseInt(field.dataset.minlength, 10);
      if (value.length < minLen) {
        errors.push('Must be at least ' + minLen + ' characters.');
      }
    }

    if (value && field.dataset.maxlength) {
      var maxLen = parseInt(field.dataset.maxlength, 10);
      if (value.length > maxLen) {
        errors.push('Must be no more than ' + maxLen + ' characters.');
      }
    }

    if (value && field.dataset.min) {
      var minVal = parseFloat(field.dataset.min);
      if (!isNaN(minVal) && parseFloat(value) < minVal) {
        errors.push('Value must be at least ' + minVal + '.');
      }
    }

    if (value && field.dataset.max) {
      var maxVal = parseFloat(field.dataset.max);
      if (!isNaN(maxVal) && parseFloat(value) > maxVal) {
        errors.push('Value must be no more than ' + maxVal + '.');
      }
    }

    if (value && field.dataset.pattern) {
      var pattern = new RegExp(field.dataset.pattern);
      if (!pattern.test(value)) {
        errors.push(field.dataset.patternMessage || 'Invalid format.');
      }
    }

    var errorContainer = field.parentNode
      ? field.parentNode.querySelector('.field-error')
      : null;

    if (errors.length > 0) {
      field.classList.add('field-invalid');
      field.classList.remove('field-valid');
      if (errorContainer) {
        errorContainer.textContent = errors[0];
        errorContainer.style.display = 'block';
      }
      return false;
    } else {
      field.classList.remove('field-invalid');
      field.classList.add('field-valid');
      if (errorContainer) {
        errorContainer.textContent = '';
        errorContainer.style.display = 'none';
      }
      return true;
    }
  }

  function validateForm(form) {
    var fields = form.querySelectorAll('input, select, textarea');
    var isValid = true;

    fields.forEach(function (field) {
      if (!validateField(field)) {
        isValid = false;
      }
    });

    return isValid;
  }

  function initFormValidation() {
    document.addEventListener('blur', function (e) {
      var field = e.target;
      if (field.matches('input, select, textarea')) {
        validateField(field);
      }
    }, true);

    document.addEventListener('input', function (e) {
      var field = e.target;
      if (field.classList.contains('field-invalid')) {
        validateField(field);
      }
    }, true);
  }

  // ============================================================
  // Counter Animation for Dashboard Stats
  // ============================================================

  function initCounterAnimations() {
    var counters = document.querySelectorAll('[data-count-to]');
    if (counters.length === 0) return;

    if (!('IntersectionObserver' in window)) {
      counters.forEach(function (counter) {
        counter.textContent = counter.dataset.countTo;
      });
      return;
    }

    var observer = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            animateCounter(entry.target);
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.3 }
    );

    counters.forEach(function (counter) {
      counter.textContent = '0';
      observer.observe(counter);
    });
  }

  function animateCounter(el) {
    var target = parseInt(el.dataset.countTo, 10);
    if (isNaN(target)) return;

    var duration = parseInt(el.dataset.countDuration, 10) || 1500;
    var prefix = el.dataset.countPrefix || '';
    var suffix = el.dataset.countSuffix || '';
    var startTime = null;

    function step(timestamp) {
      if (!startTime) startTime = timestamp;
      var progress = Math.min((timestamp - startTime) / duration, 1);

      var eased = 1 - Math.pow(1 - progress, 3);
      var current = Math.floor(eased * target);

      el.textContent = prefix + current.toLocaleString() + suffix;

      if (progress < 1) {
        requestAnimationFrame(step);
      } else {
        el.textContent = prefix + target.toLocaleString() + suffix;
      }
    }

    requestAnimationFrame(step);
  }

  // ============================================================
  // Back to Top Button
  // ============================================================

  function initBackToTop() {
    var btn = document.getElementById('back-to-top');
    if (!btn) return;

    btn.style.opacity = '0';
    btn.style.transform = 'translateY(20px)';
    btn.style.transition = 'opacity .3s, transform .3s';
    btn.style.pointerEvents = 'none';

    var scrollThreshold = 300;

    function toggleVisibility() {
      if (window.scrollY > scrollThreshold) {
        btn.style.opacity = '1';
        btn.style.transform = 'translateY(0)';
        btn.style.pointerEvents = 'auto';
      } else {
        btn.style.opacity = '0';
        btn.style.transform = 'translateY(20px)';
        btn.style.pointerEvents = 'none';
      }
    }

    window.addEventListener('scroll', toggleVisibility, { passive: true });
    toggleVisibility();

    btn.addEventListener('click', function (e) {
      e.preventDefault();
      window.scrollTo({
        top: 0,
        behavior: 'smooth',
      });
    });
  }

  // ============================================================
  // Initialize Everything on DOMContentLoaded
  // ============================================================

  document.addEventListener('DOMContentLoaded', function () {
    initMobileMenu();
    initSearch();
    initFavorites();
    initAdminCRUD();
    initScrollAnimations();
    initDarkMode();
    initBrandFilter();
    initPartsTableSort();
    initFormValidation();
    initCounterAnimations();
    initBackToTop();
  });

  // Expose public API for external use
  window.PhoneApp = {
    showNotification: showNotification,
    showLoader: showLoader,
    hideLoader: hideLoader,
    formatPrice: formatPrice,
    getCSRFToken: getCSRFToken,
    validateForm: validateForm,
    validateField: validateField,
  };
})();
