<script>
// @ts-nocheck

  import { onMount } from 'svelte';
  import { slide } from 'svelte/transition';
  import { Card } from "$lib/components/ui/card";

  // Mock data for demonstration
  const projects = [
    { title: "AI-Powered Task Manager", description: "Create a task management app that uses AI to prioritize and suggest tasks based on user behavior and deadlines." },
    { title: "Sustainable Living Tracker", description: "Develop an app that helps users track and reduce their carbon footprint through daily choices and habits." },
    { title: "Collaborative Code Editor", description: "Build a real-time collaborative code editor with syntax highlighting and version control integration." },
    // Add more project ideas...
  ];

  let y;

  onMount(() => {
    const parallax = document.querySelector('.parallax');
    window.addEventListener('scroll', () => {
      const scrollY = window.scrollY;
      parallax.style.transform = `translateY(${scrollY * 0.5}px)`;
    });
  });
</script>

<svelte:window bind:scrollY={y}/>

<div class="parallax relative space-y-8 py-12">
  {#each projects as project, i}
    <div 
      class="card-container"
      style="transform: translateY({Math.sin(y / 100 + i) * 10}px);"
      transition:slide={{ delay: i * 100, duration: 300 }}
    >
      <Card>
        <h2 class="text-2xl font-bold mb-2">{project.title}</h2>
        <p>{project.description}</p>
      </Card>
    </div>
  {/each}
</div>

<style>
  .parallax {
    will-change: transform;
  }

  .card-container {
    transition: transform 0.3s ease-out;
  }
</style>