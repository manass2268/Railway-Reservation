function fetchTrainInfo(trainNo) {
  fetch(`/your-php-endpoint.php?trainNo=${trainNo}`)
    .then(res => res.json())
    .then(data => {
      console.log(data);
      // render data into table / UI
      displayTrainInfo(data);
    })
    .catch(err => {
      console.error("API error:", err);
    });
}
