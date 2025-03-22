export interface ProjectRequest {
  projectPurpose: string;
  projectDuration: number;
  hoursPerWeek: string;
  projectTypes: {
    web: boolean;
    desktop: boolean;
    mobile: boolean;
    iotRobotics: boolean;
  };
  notes: string;
}
