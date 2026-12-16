'use client';
import 'leaflet/dist/leaflet.css';
import L from 'leaflet';
import { MapContainer, Marker, TileLayer, useMapEvents } from 'react-leaflet';

const pin = L.divIcon({ className: '', html: '<div class="nn-pin" style="width:22px;height:22px;background:#E8590C;border-radius:50%"></div>', iconSize: [22, 22], iconAnchor: [11, 11] });

function Clicks({ onPick }: { onPick: (lat: number, lon: number) => void }) {
  useMapEvents({ click: (e) => onPick(Number(e.latlng.lat.toFixed(5)), Number(e.latlng.lng.toFixed(5))) });
  return null;
}

export default function LocationPickerInner({ lat, lon, onPick }: { lat: number | null; lon: number | null; onPick: (lat: number, lon: number) => void }) {
  return (
    <div className="border border-rule" style={{ height: 260 }}>
      <MapContainer center={[lat ?? 12.9, lon ?? 80.1]} zoom={lat ? 14 : 10} style={{ height: '100%', width: '100%' }} scrollWheelZoom={false}>
        <TileLayer attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors' url="https://tile.openstreetmap.org/{z}/{x}/{y}.png" maxZoom={19} />
        <Clicks onPick={onPick} />
        {lat !== null && lon !== null && <Marker position={[lat, lon]} icon={pin} alt="Selected location" />}
      </MapContainer>
    </div>
  );
}
