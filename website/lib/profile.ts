import profile from "../content/profile.json";

export type Profile = typeof profile;

export function getProfile(): Profile {
  return profile;
}
