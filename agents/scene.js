exports.generateScene = async (plan) => {
  return [
    {
      type: "add_object",
      object: "cube",
      location: [0, 0, 0],
      scale: 2
    }
  ];
};
