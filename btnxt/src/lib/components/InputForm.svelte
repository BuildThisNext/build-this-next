<script>
  import { Button } from "$lib/components/ui/button";
  import { Input } from "$lib/components/ui/input";
  import { Select } from "$lib/components/ui/select";
  import { createEventDispatcher } from 'svelte';

  const dispatch = createEventDispatcher();

  let experienceLevel = '';
  let timeAvailability = '';
  let techStack = '';
  let goal = '';
  let customTweak = '';

  function handleSubmit() {
    dispatch('submit', { experienceLevel, timeAvailability, techStack, goal, customTweak });
  }
</script>

<form on:submit|preventDefault={handleSubmit} class="space-y-6">
  <Select bind:value={experienceLevel} label="Experience Level">
    <option value="beginner">Beginner</option>
    <option value="intermediate">Intermediate</option>
    <option value="advanced">Advanced</option>
  </Select>

  <Select bind:value={timeAvailability} label="Time Availability">
    <option value="1-2hours">1-2 hours per day</option>
    <option value="3-4hours">3-4 hours per day</option>
    <option value="5+hours">5+ hours per day</option>
  </Select>

  <Input bind:value={techStack} placeholder="Tech Stack (e.g., React, Node.js, MongoDB)" />

  <Select bind:value={goal} label="Project Goal">
    <option value="inspire">I just want to be inspired</option>
    <option value="realworld">I want to solve an unaddressed real-world problem</option>
    <option value="replicate">I want to replicate an existing solution</option>
    <option value="improve">I want to address a gap in an existing solution</option>
  </Select>

  <Input bind:value={customTweak} placeholder="Custom tweak (optional)" />

  <Button type="primary">Generate Project Ideas</Button>
</form>