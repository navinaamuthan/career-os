import { ImageResponse } from "next/og";
import { getProfile } from "@/lib/profile";

export const size = { width: 1200, height: 630 };
export const contentType = "image/png";

export default function Image() {
  const profile = getProfile();
  return new ImageResponse(
    (
      <div
        style={{
          height: "100%",
          width: "100%",
          display: "flex",
          flexDirection: "column",
          justifyContent: "flex-end",
          background: "linear-gradient(135deg, #e7efe9 0%, #f3ebe0 55%, #d9e4dc 100%)",
          padding: 64,
          color: "#12201a",
          fontSize: 48,
        }}
      >
        <div style={{ fontSize: 64, fontWeight: 700, color: "#2f5d50" }}>
          {profile.personal.full_name}
        </div>
        <div style={{ marginTop: 16, fontSize: 28 }}>
          Mechanical Engineering · Energy Systems · Simulation
        </div>
      </div>
    ),
    { ...size }
  );
}
