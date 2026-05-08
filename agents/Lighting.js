exports.generateLighting = async () => {
  return [
    {
      type: "add_light",
      light_type: "SUN",
      energy: 5
    }
  ];
};
