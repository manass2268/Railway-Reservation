<?php
header('Content-Type: application/json');

$source = $_GET['source'] ?? '';
$destination = $_GET['destination'] ?? '';
$date = $_GET['date'] ?? '';
if (!$source || !$destination || !$date) {
    echo json_encode(['error'=>'Missing source, destination or date']);
    exit;
}

$date = date('d-m-Y', strtotime($date));
$apiKey = "YOUR_API_KEY_HERE";

// 1️⃣ Get trains between stations
$apiUrl = "https://indianrailapi.com/api/v2/between/source/$source/destination/$destination/apikey/$apiKey/date/$date/";

$ch = curl_init();
curl_setopt($ch, CURLOPT_URL, $apiUrl);
curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
curl_setopt($ch, CURLOPT_SSL_VERIFYPEER, false);
$response = curl_exec($ch);
curl_close($ch);

$data = json_decode($response,true);
$trainsResult = [];

if(!isset($data['Trains'])) {
    echo json_encode(['trains'=>[]]);
    exit;
}

// Loop over trains & get live route for each
foreach($data['Trains'] as $t) {
    $trainNumber = $t['TrainNo'];

    // Get live route for train
    $liveUrl = "https://indianrailapi.com/api/v2/livetrainstatus/apikey/$apiKey/trainnumber/$trainNumber/date/$date/";
    $ch = curl_init();
    curl_setopt($ch, CURLOPT_URL, $liveUrl);
    curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
    curl_setopt($ch, CURLOPT_SSL_VERIFYPEER,false);
    $trainResp = curl_exec($ch);
    curl_close($ch);

    $trainData = json_decode($trainResp,true);
    if(!$trainData || !isset($trainData['TrainRoute'])) continue;

    $route=[];
    foreach($trainData['TrainRoute'] as $st){
        $route[] = [
            'station_name' => $st['StationName'],
            'scheduled_arrival' => $st['SchArr'],
            'scheduled_departure' => $st['SchDep'],
            'lat' => $st['Latitude'] ?? null,
            'lng' => $st['Longitude'] ?? null
        ];
    }

    // Check if source->destination exist in route order
    $stationNames = array_column($route,'station_name');
    if(array_search($source,$stationNames) < array_search($destination,$stationNames)) {
        $trainsResult[] = [
            'train_number'=>$trainData['TrainNumber'] ?? '',
            'train_name'=>$trainData['TrainName'] ?? '',
            'current_status'=>$trainData['CurrentStation'] ?? '',
            'current_lat'=>$trainData['CurrentLat'] ?? null,
            'current_lng'=>$trainData['CurrentLng'] ?? null,
            'route'=>$route
        ];
    }
}

echo json_encode(['trains'=>$trainsResult]);
