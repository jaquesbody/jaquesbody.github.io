// Copy to clipboard
document.querySelectorAll('.copy-btn').forEach(function(btn) {
  btn.addEventListener('click', function() {
    const text = btn.getAttribute('data-copy');
    if (!text) return;
    navigator.clipboard.writeText(text).then(function() {
      btn.classList.add('copied');
      btn.innerHTML = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="20 6 9 17 4 12"/></svg>';
      setTimeout(function() {
        btn.classList.remove('copied');
        btn.innerHTML = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>';
      }, 2000);
    }).catch(function() {
      btn.textContent = 'failed';
      setTimeout(function() {
        btn.textContent = 'copy';
      }, 2000);
    });
  });
});

// Print / save PDF
document.querySelectorAll('[data-print]').forEach(function(btn) {
  btn.addEventListener('click', function() {
    window.print();
  });
});

// Skills map dialog
const skillsBtn = document.querySelector('[data-skills-map]');
const skillsDialog = document.getElementById('skills-map');
if (skillsBtn && skillsDialog) {
  const skillItems = skillsDialog.querySelectorAll('[data-skill]');
  const skillPops = skillsDialog.querySelectorAll('[data-skill-pop]');
  const skillMaps = skillsDialog.querySelectorAll('.cv-map-wrap');
  const mapTabs = skillsDialog.querySelectorAll('[data-map-tab]');
  const mapTabsWrap = skillsDialog.querySelector('.cv-skills__tabs');
  const mapPanes = skillsDialog.querySelectorAll('[data-map-pane]');
  const mapTitle = document.getElementById('skills-map-title');

  function clearSkills() {
    skillPops.forEach(function(pop) {
      pop.setAttribute('hidden', '');
    });
    skillItems.forEach(function(item) {
      item.setAttribute('aria-current', 'false');
    });
    skillMaps.forEach(function(map) {
      map.classList.remove('is-focused');
    });
  }

  function showSkill(id) {
    skillPops.forEach(function(pop) {
      if (pop.getAttribute('data-skill-pop') === id) {
        pop.removeAttribute('hidden');
      } else {
        pop.setAttribute('hidden', '');
      }
    });
    skillItems.forEach(function(item) {
      item.setAttribute('aria-current', item.getAttribute('data-skill') === id ? 'true' : 'false');
    });
    skillMaps.forEach(function(map) {
      const item = map.querySelector('[data-skill="' + id + '"]');
      map.classList.toggle('is-focused', !!item);
    });
  }

  function showMap(key) {
    mapPanes.forEach(function(pane) {
      if (pane.getAttribute('data-map-pane') === key) {
        pane.removeAttribute('hidden');
      } else {
        pane.setAttribute('hidden', '');
      }
    });
    let activeIndex = 0;
    let activeTitle = '';
    mapTabs.forEach(function(tab, index) {
      const active = tab.getAttribute('data-map-tab') === key;
      tab.setAttribute('aria-selected', active ? 'true' : 'false');
      tab.tabIndex = active ? 0 : -1;
      if (active) {
        activeIndex = index;
        activeTitle = tab.getAttribute('data-map-title') || tab.textContent;
      }
    });
    if (mapTabsWrap) {
      mapTabsWrap.setAttribute('data-active', key);
      mapTabsWrap.style.setProperty('--cv-tab-index', activeIndex);
    }
    if (mapTitle && activeTitle) mapTitle.textContent = activeTitle;
    clearSkills();
  }

  mapTabs.forEach(function(tab, index) {
    tab.addEventListener('click', function() {
      showMap(tab.getAttribute('data-map-tab'));
    });
    tab.addEventListener('keydown', function(event) {
      const last = mapTabs.length - 1;
      let next = null;
      if (event.key === 'ArrowRight') next = index === last ? 0 : index + 1;
      else if (event.key === 'ArrowLeft') next = index === 0 ? last : index - 1;
      else if (event.key === 'Home') next = 0;
      else if (event.key === 'End') next = last;
      if (next === null) return;
      event.preventDefault();
      mapTabs[next].focus();
      showMap(mapTabs[next].getAttribute('data-map-tab'));
    });
  });

  skillsBtn.addEventListener('click', function() {
    showMap(mapTabs.length ? mapTabs[0].getAttribute('data-map-tab') : 'skills');
    if (typeof skillsDialog.showModal === 'function') {
      skillsDialog.showModal();
    } else {
      skillsDialog.setAttribute('open', '');
    }
  });

  const skillsClose = skillsDialog.querySelector('[data-close-skills]');
  if (skillsClose) {
    skillsClose.addEventListener('click', function() {
      if (typeof skillsDialog.close === 'function') {
        skillsDialog.close();
      } else {
        skillsDialog.removeAttribute('open');
        clearSkills();
      }
    });
  }

  // Hover, focus or tap a node to lift its work into the centre of the graph.
  skillItems.forEach(function(item) {
    const id = item.getAttribute('data-skill');
    function selectSkill() {
      showSkill(id);
    }
    item.addEventListener('pointerdown', selectSkill);
    item.addEventListener('mouseenter', selectSkill);
    item.addEventListener('focus', selectSkill);
    item.addEventListener('click', selectSkill);
    item.addEventListener('keydown', function(event) {
      if (event.key === 'Enter' || event.key === ' ') {
        event.preventDefault();
        selectSkill();
      }
    });
  });

  skillsDialog.addEventListener('close', clearSkills);

  // A press on a node opens its quick view; a press anywhere else, including
  // the popup itself, closes it. Pointer down is used rather than click so the
  // gesture that opens the popup can never also close it.
  skillsDialog.addEventListener('pointerdown', function(event) {
    if (event.target.closest('[data-skill]') || event.target.closest('.cv-skill-pop a')) return;
    clearSkills();
  });
}
