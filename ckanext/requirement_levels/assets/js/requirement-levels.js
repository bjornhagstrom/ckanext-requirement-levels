/* The buttons above the dataset form show or hide the recommended and optional fields. Nothing is remembered
   between page loads: every load starts with the required and recommended fields. */
(function () {
  'use strict';

  function toggle(wrapper, button, level) {
    var attribute = 'data-show-' + level;
    var wasShown = wrapper.hasAttribute(attribute);
    if (wasShown) {
      wrapper.removeAttribute(attribute);
    } else {
      wrapper.setAttribute(attribute, '');
    }
    button.setAttribute('aria-pressed', String(!wasShown));
  }

  function init(wrapper) {
    var buttons = wrapper.querySelectorAll('.rl-toolbar__btn[data-level-btn]');
    Array.prototype.forEach.call(buttons, function (button) {
      var level = button.getAttribute('data-level-btn');
      if (level === 'required') return;
      button.addEventListener('click', function () { toggle(wrapper, button, level); });
    });
    wrapper.setAttribute('data-rl-ready', '');
    var toolbar = wrapper.querySelector('.rl-toolbar');
    if (toolbar) toolbar.removeAttribute('hidden');
  }

  document.addEventListener('DOMContentLoaded', function () {
    Array.prototype.forEach.call(document.querySelectorAll('.rl-levels'), init);
  });
}());
