import { NextResponse } from 'next/server';
import { CHENNAI_NODES } from '@/lib/chennai-data';

const donationsStore = [
  {
    donor_id: 'DON_01',
    name: CHENNAI_NODES.DON_01.name,
    food_category: 'Cooked_Meals',
    quantity_kg: 60.0,
    storage_type: 'Insulated Container',
    reported_shelf_life_hours: 4.5,
    status: 'Available',
    createdAt: '11:45 AM Today',
  },
  {
    donor_id: 'DON_02',
    name: CHENNAI_NODES.DON_02.name,
    food_category: 'Cooked_Meals',
    quantity_kg: 50.0,
    storage_type: 'Insulated Container',
    reported_shelf_life_hours: 4.0,
    status: 'Assigned',
    createdAt: '11:30 AM Today',
  },
  {
    donor_id: 'DON_03',
    name: CHENNAI_NODES.DON_03.name,
    food_category: 'Cooked_Meals',
    quantity_kg: 80.0,
    storage_type: 'Insulated Container',
    reported_shelf_life_hours: 4.5,
    status: 'Picked_Up',
    createdAt: '12:00 PM Today',
  },
];

export async function GET() {
  return NextResponse.json({ donations: donationsStore });
}

export async function POST(request: Request) {
  try {
    const body = await request.json();
    if (!body.quantity_kg || body.quantity_kg <= 0) {
      return NextResponse.json({ error: 'Invalid quantity_kg' }, { status: 400 });
    }

    const newDonation = {
      donor_id: body.donor_id || `DON-${Date.now().toString().slice(-4)}`,
      name: body.name || 'SRM Tech Park Food Court',
      food_category: body.food_category || 'Cooked_Meals',
      quantity_kg: Number(body.quantity_kg),
      storage_type: body.storage_type || 'Insulated Container',
      reported_shelf_life_hours: Number(body.reported_shelf_life_hours) || 4.5,
      status: 'Available',
      createdAt: 'Just Now',
    };

    donationsStore.unshift(newDonation);
    return NextResponse.json({ success: true, donation: newDonation });
  } catch (err: any) {
    return NextResponse.json({ error: err.message }, { status: 500 });
  }
}

