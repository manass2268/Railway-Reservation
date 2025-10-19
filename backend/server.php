<?php
$apikey = "YOUR_KEY_HERE";
$trainNo = $_GET['trainNo'];  // e.g. passed via query param
$url = "http://indianrailapi.com/api/v2/TrainInformation/apikey/{$apikey}/TrainNumber/{$trainNo}/";

// Use cURL or file_get_contents
$ch = curl_init();
curl_setopt($ch, CURLOPT_URL, $url);
curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
$response = curl_exec($ch);
curl_close($ch);

// Decode JSON
$data = json_decode($response, true);

// Now $data has train information — stations, timings, etc.
header('Content-Type: application/json');
echo json_encode($data);
?>
