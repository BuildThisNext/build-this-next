import { SkillLevel } from './api';
import { SelectOption } from './common';

export const EXPERIENCE_LEVEL_OPTIONS: SelectOption<SkillLevel>[] = [
  { value: SkillLevel.AMATEUR, label: 'Amateur' },
  { value: SkillLevel.NOVICE, label: 'Novice' },
  { value: SkillLevel.ADVANCED, label: 'Advanced' },
];

export const PROJECT_GOAL_OPTIONS: SelectOption<string>[] = [
  { value: 'I want to take part in a competition.', label: 'I want to take part in a competition.' },
  { value: 'I want to learn new skills.', label: 'I want to learn new skills.' },
  { value: 'I want to build a portfolio project.', label: 'I want to build a portfolio project.' },
  { value: 'I want to solve a problem.', label: 'I want to solve a problem.' },
];

export const PROJECT_TYPE_OPTIONS = [
  { key: 'web', label: 'Web' },
  { key: 'desktop', label: 'Desktop' },
  { key: 'mobile', label: 'Mobile' },
  { key: 'iotRobotics', label: 'IoT/Robotics' },
  { key: 'aiMl', label: 'AI/ML' },
  { key: 'other', label: 'Other' },
] as const;

export const FORM_VALIDATION_RULES = {
  HOURS_PER_WEEK: { min: 1, max: 168 },
  PROJECT_DURATION: { min: 1, max: 52 },
  INTEREST_MAX_LENGTH: 50,
  INDUSTRY_TAG_MAX_LENGTH: 30,
} as const;

export const DEFAULT_FORM_VALUES = {
  PROJECT_DURATION: 4,
  HOURS_PER_WEEK: 10,
  EXPERIENCE_LEVEL: SkillLevel.NOVICE,
  PROJECT_GOAL: 'I want to take part in a competition.',
} as const;
