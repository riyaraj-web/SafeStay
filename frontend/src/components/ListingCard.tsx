'use client'

import { MapPin, DollarSign, Users, Shield, Phone } from 'lucide-react'

interface Props {
  listing: any
  rank: number
}

export default function ListingCard({ listing, rank }: Props) {
  return (
    <div className="bg-white rounded-lg shadow-lg p-6 hover:shadow-xl transition">
      <div className="flex items-start justify-between mb-4">
        <div className="flex-1">
          <div className="flex items-center gap-2 mb-2">
            <span className="bg-indigo-600 text-white text-sm font-bold px-3 py-1 rounded-full">
              #{rank}
            </span>
            <h3 className="text-xl font-semibold text-gray-900">{listing.title}</h3>
          </div>
          <p className="text-gray-600 text-sm">{listing.description}</p>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-4 mb-4">
        <div className="flex items-center gap-2 text-gray-700">
          <MapPin className="w-4 h-4" />
          <span className="text-sm">{listing.sector}, {listing.area}</span>
        </div>
        <div className="flex items-center gap-2 text-gray-700">
          <DollarSign className="w-4 h-4" />
          <span className="text-sm font-semibold">₹{listing.price}/month</span>
        </div>
        <div className="flex items-center gap-2 text-gray-700">
          <Users className="w-4 h-4" />
          <span className="text-sm capitalize">{listing.room_type} • {listing.gender_preference}</span>
        </div>
      </div>

      {/* Safety Features */}
      <div className="flex flex-wrap gap-2 mb-4">
        {listing.has_cctv && (
          <span className="bg-green-100 text-green-800 text-xs px-2 py-1 rounded flex items-center gap-1">
            <Shield className="w-3 h-3" /> CCTV
          </span>
        )}
        {listing.has_security_guard && (
          <span className="bg-green-100 text-green-800 text-xs px-2 py-1 rounded flex items-center gap-1">
            <Shield className="w-3 h-3" /> Security
          </span>
        )}
        {listing.on_main_road && (
          <span className="bg-blue-100 text-blue-800 text-xs px-2 py-1 rounded">
            Main Road
          </span>
        )}
      </div>

      {listing.safety && (
        <div className="mb-4 rounded-xl bg-emerald-50 p-3">
          <p className="text-sm font-bold text-emerald-900">Safety score: {listing.safety.overall_score}/100</p>
          <p className="mt-1 text-xs text-emerald-800">{listing.safety.explanation}</p>
        </div>
      )}

      {listing.rent_fairness && (
        <p className="mb-3 text-sm text-slate-700">
          <span className="font-bold">Rent check:</span> {listing.rent_fairness.verdict.replace('_', ' ')} at {listing.rent_fairness.explanation}
        </p>
      )}

      {listing.scam && (
        <p className={`mb-3 text-sm font-semibold ${listing.scam.is_suspicious ? 'text-rose-700' : 'text-emerald-700'}`}>
          Scam risk: {listing.scam.risk_level}
        </p>
      )}

      {/* Amenities */}
      {listing.amenities && listing.amenities.length > 0 && (
        <div className="flex flex-wrap gap-2">
          {listing.amenities.slice(0, 5).map((amenity: string) => (
            <span key={amenity} className="bg-gray-100 text-gray-700 text-xs px-2 py-1 rounded">
              {amenity}
            </span>
          ))}
          {listing.amenities.length > 5 && (
            <span className="text-xs text-gray-500">+{listing.amenities.length - 5} more</span>
          )}
        </div>
      )}

      {listing.landlord_phone && (
        <div className="mt-4 pt-4 border-t">
          <a
            href={`tel:${listing.landlord_phone.replace(/[^\d+]/g, '')}`}
            aria-label={`Call landlord at ${listing.landlord_phone}`}
            className="flex w-full items-center justify-center gap-2 rounded-lg bg-indigo-600 py-2 text-white transition hover:bg-indigo-700"
          >
            <Phone className="h-4 w-4" aria-hidden="true" />
            Contact Landlord <span className="text-sm text-indigo-100">{listing.landlord_phone}</span>
          </a>
        </div>
      )}
    </div>
  )
}
