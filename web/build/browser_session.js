(() => {
  const key = document.currentScript.dataset.sessionApp + ":web-auth-slot";
  const slotPattern = /^[a-f0-9]{32}$/;
  let releaseLock;

  function freshSlot() {
    return Array.from(crypto.getRandomValues(new Uint8Array(16)),
      byte => byte.toString(16).padStart(2, "0")).join("");
  }

  function readSlot() {
    try { return sessionStorage.getItem(key); } catch (_) { return null; }
  }

  function writeSlot(slot) {
    try {
      if (slot) sessionStorage.setItem(key, slot);
      else sessionStorage.removeItem(key);
    } catch (_) {
      // Private browsing or a storage policy can disable reload recovery.
    }
  }

  function claim(slot) {
    return new Promise(resolve => {
      navigator.locks.request(key + ":" + slot, {ifAvailable: true}, lock => {
        if (!lock) return resolve(false);
        return new Promise(release => {
          releaseLock = release;
          resolve(true);
        });
      }).catch(() => resolve(false));
    });
  }

  async function reserve(previous) {
    let slot = previous && slotPattern.test(previous) ? previous : freshSlot();
    if (navigator.locks) {
      if (!await claim(slot)) {
        slot = freshSlot();
        if (!await claim(slot)) {
          writeSlot(null);
          return slot;
        }
      }
      writeSlot(slot);
    } else {
      // Keep a distinct identity in this document when reload cannot be proven safe.
      writeSlot(null);
    }
    return slot;
  }

  const navigation = performance.getEntriesByType("navigation")[0];
  // sessionStorage may have been copied by an opener or Duplicate Tab.
  // Only a reload can reuse a selector and only while holding its exclusive lease.
  let current = reserve(navigation?.type === "reload" ? readSlot() : null);
  window.institutionalTabSession = {
    scope: () => current,
    discard: () => {
      writeSlot(null);
      releaseLock?.();
      releaseLock = undefined;
      current = reserve(null);
    },
  };
})();
