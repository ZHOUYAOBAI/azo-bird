// 导航 / 目录高亮 / 入场动效 / 返回顶部 —— 零依赖
(function () {
  document.documentElement.classList.add('has-js');

  // 移动端菜单
  var toggle = document.querySelector('.nav-toggle');
  var links = document.querySelector('.nav-links');
  if (toggle && links) {
    toggle.addEventListener('click', function () { links.classList.toggle('open'); });
    links.addEventListener('click', function (e) {
      if (e.target.tagName === 'A') links.classList.remove('open');
    });
    document.addEventListener('click', function (e) {
      if (!e.target.closest('.nav')) links.classList.remove('open');
    });
  }

  // 当前页导航高亮
  var here = location.pathname.split('/').pop() || 'index.html';
  document.querySelectorAll('.nav-links a').forEach(function (a) {
    var f = a.getAttribute('href').split('/').pop();
    if (f === here || (here === '' && f === 'index.html')) a.classList.add('on');
  });

  // 入场动效：对 .reveal 元素做 IntersectionObserver 淡入
  var reveals = Array.prototype.slice.call(document.querySelectorAll('.reveal'));
  if (reveals.length) {
    if ('IntersectionObserver' in window) {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) {
          if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); }
        });
      }, { threshold: .08, rootMargin: '0px 0px -30px 0px' });
      reveals.forEach(function (el) { io.observe(el); });
    } else {
      reveals.forEach(function (el) { el.classList.add('in'); });
    }
  }

  // 剧本目录滚动高亮
  var tocLinks = Array.prototype.slice.call(document.querySelectorAll('.toc a[href^="#"]'));
  if (tocLinks.length && 'IntersectionObserver' in window) {
    var targets = tocLinks
      .map(function (a) { return document.querySelector(a.getAttribute('href')); })
      .filter(Boolean);
    var io2 = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        tocLinks.forEach(function (a) {
          a.classList.toggle('on', a.getAttribute('href') === '#' + en.target.id);
        });
      });
    }, { rootMargin: '-80px 0px -70% 0px' });
    targets.forEach(function (t) { io2.observe(t); });
  }

  // 返回顶部
  var top = document.querySelector('.totop');
  if (top) {
    var onScroll = function () { top.classList.toggle('show', window.scrollY > 600); };
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
    top.addEventListener('click', function () { window.scrollTo({ top: 0, behavior: 'smooth' }); });
  }

  // ---------- 滚动进度条 / 导航状态 / 返回顶部进度环 ----------
  var progress = document.createElement('div');
  progress.className = 'progress';
  document.body.appendChild(progress);
  var ring = document.querySelector('.tr-fg');
  var RING_LEN = 138.2;

  function syncScroll() {
    var doc = document.documentElement;
    var max = doc.scrollHeight - window.innerHeight;
    var pct = max > 0 ? Math.min(1, Math.max(0, window.scrollY / max)) : 0;
    progress.style.width = (pct * 100) + '%';
    if (ring) ring.style.strokeDashoffset = String(RING_LEN * (1 - pct));
    if (window.scrollY > 80) document.body.classList.add('scrolled');
    else document.body.classList.remove('scrolled');
  }
  window.addEventListener('scroll', syncScroll, { passive: true });
  window.addEventListener('resize', syncScroll);
  syncScroll();

  // ---------- 数据条数字滚动 ----------
  function runCount(el) {
    var node = el.firstChild;
    if (!node || node.nodeType !== 3) return;
    var text = node.nodeValue;
    var m = /\d+/.exec(text);
    if (!m) return;
    var to = parseInt(m[0], 10);
    var span = document.createElement('span');
    span.className = 'cnt';
    span.textContent = '0';
    var frag = document.createDocumentFragment();
    if (m.index > 0) frag.appendChild(document.createTextNode(text.slice(0, m.index)));
    frag.appendChild(span);
    if (m.index + m[0].length < text.length) {
      frag.appendChild(document.createTextNode(text.slice(m.index + m[0].length)));
    }
    el.replaceChild(frag, node);
    var start = null, dur = 1100;
    function step(ts) {
      if (start === null) start = ts;
      var p = Math.min(1, (ts - start) / dur);
      var eased = 1 - Math.pow(1 - p, 3);
      span.textContent = String(Math.round(to * eased));
      if (p < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }
  var statNums = document.querySelectorAll('.stat .n');
  if (statNums.length && 'IntersectionObserver' in window) {
    var ioCount = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { runCount(en.target); ioCount.unobserve(en.target); }
      });
    }, { threshold: .55 });
    statNums.forEach(function (s) { ioCount.observe(s); });
  } else {
    statNums.forEach(runCount);
  }

  // ---------- 剧照灯箱 ----------
  var galleryItems = document.querySelectorAll('[data-lb]');
  if (galleryItems.length) {
    var lb = document.createElement('div');
    lb.className = 'lightbox';
    lb.setAttribute('aria-hidden', 'true');
    lb.innerHTML = '<button class="lb-close" aria-label="关闭">✕</button>' +
      '<figure class="lb-fig"><img class="lb-img" alt="">' +
      '<figcaption class="lb-cap"><span class="lb-scene"></span>' +
      '<span class="lb-text"></span><a class="lb-go" href="#">去剧本里这一场 →</a></figcaption></figure>';
    document.body.appendChild(lb);
    var lbImg = lb.querySelector('.lb-img');
    var lbScene = lb.querySelector('.lb-scene');
    var lbText = lb.querySelector('.lb-text');
    var lbGo = lb.querySelector('.lb-go');

    function closeLb() {
      lb.classList.remove('open');
      document.body.style.overflow = '';
    }
    galleryItems.forEach(function (item) {
      item.addEventListener('click', function (e) {
        e.preventDefault();
        lbImg.src = item.getAttribute('data-lb');
        lbImg.alt = item.getAttribute('data-alt') || '';
        lbScene.textContent = item.getAttribute('data-scene') || '';
        lbText.textContent = item.getAttribute('data-cap') || '';
        lbGo.href = item.getAttribute('data-href') || '#';
        lb.classList.add('open');
        document.body.style.overflow = 'hidden';
      });
    });
    lb.addEventListener('click', function (e) { if (e.target === lb) closeLb(); });
    lb.querySelector('.lb-close').addEventListener('click', closeLb);
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeLb(); });
  }

  // ---------- 卡片微倾斜 ----------
  var calm = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (!calm) {
    document.querySelectorAll('.card, .dm-item, .gal-item').forEach(function (el) {
      var raf = null;
      el.addEventListener('pointermove', function (e) {
        if (el.classList.contains('reveal') && !el.classList.contains('in')) return;
        var r = el.getBoundingClientRect();
        var px = (e.clientX - r.left) / r.width - .5;
        var py = (e.clientY - r.top) / r.height - .5;
        if (raf) cancelAnimationFrame(raf);
        raf = requestAnimationFrame(function () {
          var tf = 'perspective(1000px) rotateX(' + (-py * 5).toFixed(2) + 'deg) rotateY(';
          tf += (px * 6).toFixed(2) + 'deg) translateY(-6px)';
          el.style.transform = tf;
        });
      });
      el.addEventListener('pointerleave', function () { el.style.transform = ''; });
    });
  }

  // ---------- 按钮涟漪 ----------
  document.querySelectorAll('.btn').forEach(function (b) {
    b.addEventListener('click', function (e) {
      var r = b.getBoundingClientRect();
      var size = Math.max(r.width, r.height) * 1.6;
      var s = document.createElement('span');
      s.className = 'ripple';
      s.style.width = s.style.height = size + 'px';
      s.style.left = (e.clientX - r.left - size / 2) + 'px';
      s.style.top = (e.clientY - r.top - size / 2) + 'px';
      b.appendChild(s);
      setTimeout(function () { s.remove(); }, 640);
    });
  });

  // 歌曲展示栏 · 自定义播放器（零依赖）
  function fmt(t) {
    if (!isFinite(t)) return '0:00';
    var m = Math.floor(t / 60), s = Math.floor(t % 60);
    return m + ':' + (s < 10 ? '0' : '') + s;
  }
  document.querySelectorAll('.player').forEach(function (box) {
    var src = box.getAttribute('data-src');
    if (!src) return;
    var audio = new Audio(src);
    audio.preload = 'metadata';
    var btn = box.querySelector('.player-btn');
    var fill = box.querySelector('.player-fill');
    var knob = box.querySelector('.player-knob');
    var bar = box.querySelector('.player-bar');
    var tCur = box.querySelector('.player-time');
    var tDur = box.querySelector('.player-dur');

    function setPlaying(on) {
      box.classList.toggle('playing', on);
      btn.setAttribute('aria-label', on ? '暂停' : '播放');
    }
    btn.addEventListener('click', function () {
      if (audio.paused) { audio.play().catch(function () { setPlaying(false); }); }
      else { audio.pause(); }
    });
    audio.addEventListener('play', function () { setPlaying(true); });
    audio.addEventListener('pause', function () { setPlaying(false); });
    audio.addEventListener('ended', function () { setPlaying(false); audio.currentTime = 0; });
    audio.addEventListener('timeupdate', function () {
      var pct = audio.duration ? (audio.currentTime / audio.duration) : 0;
      if (fill) fill.style.width = (pct * 100) + '%';
      if (knob) knob.style.left = (pct * 100) + '%';
      if (tCur) tCur.textContent = fmt(audio.currentTime);
    });
    audio.addEventListener('loadedmetadata', function () {
      if (tDur && isFinite(audio.duration)) tDur.textContent = fmt(audio.duration);
    });
    // 点/拖进度条跳转
    function seek(e) {
      if (!audio.duration) return;
      var r = bar.getBoundingClientRect();
      var x = (e.touches ? e.touches[0].clientX : e.clientX) - r.left;
      var pct = Math.max(0, Math.min(1, x / r.width));
      audio.currentTime = pct * audio.duration;
    }
    if (bar) {
      bar.addEventListener('click', seek);
      var dragging = false;
      bar.addEventListener('mousedown', function () { dragging = true; });
      document.addEventListener('mouseup', function () { dragging = false; });
      document.addEventListener('mousemove', function (e) { if (dragging) seek(e); });
    }
  });
})();
