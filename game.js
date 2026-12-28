// The rules in world.json run first. Add custom interactions here.
// Type definitions and more events live in sdk/loaded.d.ts.
Loaded.on("interact", ({ object }) => {
  if (!object.trigger && (object.kind === "arcade" || object.kind === "blue")) {
    Loaded.say("High score challenge • " + object.name);
  }
});
