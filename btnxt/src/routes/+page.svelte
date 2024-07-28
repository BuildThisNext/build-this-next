<script>
  import { fly } from 'svelte/transition';
  import InputForm from '$lib/components/InputForm.svelte';
  import ProjectList from '$lib/components/ProjectList.svelte';

  let showResults = false;

  function handleSubmit() {
    showResults = true;
  }
</script>


<div class="flex justify-center items-center min-h-screen">
  <div class="bg-white bg-opacity-80 p-6 rounded-lg shadow-lg max-w-md w-full">
    <h2 class="text-2xl font-bold mb-4">Input your preferences</h2>
 {#if !showResults}
    <InputForm on:submit={handleSubmit} />
  {:else}
    <div in:fly="{{ y: 50, duration: 500 }}">
      <ProjectList />
    </div>
  {/if}    <button class="bg-blue-500 hover:bg-blue-600 text-white font-bold py-2 px-4 rounded">
      Submit
    </button>
  </div>
</div>