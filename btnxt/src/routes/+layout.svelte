<script>
  import { onMount } from 'svelte';
  import Header from '$lib/components/Header.svelte';
  import Footer from '$lib/components/Footer.svelte';

  let gradientElement;

  onMount(() => {
    const animate = () => {
      const time = Date.now() * 0.001;
      const x = Math.sin(time) * 0.5 + 0.5;
      const y = Math.cos(time) * 0.5 + 0.5;
      gradientElement.style.setProperty('--gradient-x', `${x * 100}%`);
      gradientElement.style.setProperty('--gradient-y', `${y * 100}%`);
      requestAnimationFrame(animate);
    };
    animate();
  });
</script>

<div class="relative min-h-screen overflow-hidden" align="center">
  <div bind:this={gradientElement} class="gradient-background"></div>
  
  <div class="relative z-10 min-h-screen flex flex-col">
    <Header />
    <main class="flex justify-center items-center min-h-screen">
      <slot/>
    </main>
    <Footer />
  </div>
</div>

<style>
  .gradient-background {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background: linear-gradient(
      45deg,
      rgba(255, 0, 0, 0.5) 0%,
      rgba(0, 255, 0, 0.5) 50%,
      rgba(0, 0, 255, 0.5) 100%
    );
    background-size: 400% 400%;
    animation: gradientAnimation 15s ease infinite;
    filter: blur(100px);
    z-index: 0;
  }

  @keyframes gradientAnimation {
    0% {
      background-position: 0% 50%;
    }
    50% {
      background-position: 100% 50%;
    }
    100% {
      background-position: 0% 50%;
    }
  }
</style>