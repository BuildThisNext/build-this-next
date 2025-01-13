<script lang="ts">
  import * as Select from "$lib/components/ui/select/index.js";
  import { Input } from "$lib/components/ui/input";
  import { Button } from "$lib/components/ui/button";
	// import Page from "../../routes/+page.svelte";
	import ProjectList from "./ProjectList.svelte";
  import { fly } from 'svelte/transition';


  let experienceLevel: string;
  let timeAvailability: string;
  let techStack: string;
  let goal: string;

  const experienceLevels = [
    { value: "beginner", label: "Beginner" },
    { value: "intermediate", label: "Intermediate" },
    { value: "advanced", label: "Advanced" }
  ];

  const timeAvailabilities = [
    { value: "1-2hours", label: "1-2 hours per day" },
    { value: "3-4hours", label: "3-4 hours per day" },
    { value: "5+hours", label: "5+ hours per day" }
  ];

  const goals = [
    { value: "inspire", label: "I just want to be inspired" },
    { value: "realworld", label: "I want to solve an unaddressed real-world problem" },
    { value: "replicate", label: "I want to replicate an existing solution" },
    { value: "improve", label: "I want to address a gap in an existing solution" }
  ];

  let showResults = false;

  function handleSubmit() {
    showResults = true;
  }

 
</script>

{#if !showResults}
   <form on:submit|preventDefault={handleSubmit} class="space-y-6">
  <Select.Root bind:value={experienceLevel}>
    <Select.Trigger class="w-full">
      <Select.Value placeholder="Select Experience Level" />
    </Select.Trigger>
    <Select.Content>
      <Select.Group>
        <Select.Label>Experience Level</Select.Label>
        {#each experienceLevels as level}
          <Select.Item value={level.value}>{level.label}</Select.Item>
        {/each}
      </Select.Group>
    </Select.Content>
  </Select.Root>

  <Select.Root bind:value={timeAvailability}>
    <Select.Trigger class="w-full">
      <Select.Value placeholder="Select Time Availability" />
    </Select.Trigger>
    <Select.Content>
      <Select.Group>
        <Select.Label>Time Availability</Select.Label>
        {#each timeAvailabilities as time}
          <Select.Item value={time.value}>{time.label}</Select.Item>
        {/each}
      </Select.Group>
    </Select.Content>
  </Select.Root>

  <Input bind:value={techStack} placeholder="Tech Stack (e.g., React, Node.js, MongoDB)" />

  <Select.Root bind:value={goal}>
    <Select.Trigger class="w-full">
      <Select.Value placeholder="Select Project Goal" />
    </Select.Trigger>
    <Select.Content>
      <Select.Group>
        <Select.Label>Project Goal</Select.Label>
        {#each goals as g}
          <Select.Item value={g.value}>{g.label}</Select.Item>
        {/each}
      </Select.Group>
    </Select.Content>
  </Select.Root>

  <Button type="submit">Submit</Button>
</form>
  {:else}
    <div in:fly="{{ y: 50, duration: 500 }}">
      <ProjectList />
    </div>
  {/if}

