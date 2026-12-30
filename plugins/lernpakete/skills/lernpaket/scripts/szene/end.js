colours();
init();
new ResizeObserver(()=>{resize();invalidate()}).observe(el);
new IntersectionObserver(es=>{drawActive=es.some(e=>e.isIntersecting);invalidate()}).observe(el);
plus.on(()=>{colours();sync();resize();invalidate()});
sync();resize();invalidate();
})();
</script>
