"""Pin the two browser libraries; Python builds never download them."""

# SHA-384 hashes were computed from cached CDN bytes on 2026-11-16.
MAP_ASSETS = {
    "leaflet_css": {
        "url": "https://unpkg.com/leaflet@1.9.4/dist/leaflet.css",
        "integrity": "sha384-sHL9NAb7lN7rfvG5lfHpm643Xkcjzp4jFvuavGOndn6pjVqS6ny56CAt3nsEVT4H"
    },
    "cluster_css": {
        "url": "https://unpkg.com/leaflet.markercluster@1.5.3/dist/MarkerCluster.css",
        "integrity": "sha384-pmjIAcz2bAn0xukfxADbZIb3t8oRT9Sv0rvO+BR5Csr6Dhqq+nZs59P0pPKQJkEV"
    },
    "leaflet_js": {
        "url": "https://unpkg.com/leaflet@1.9.4/dist/leaflet.js",
        "integrity": "sha384-cxOPjt7s7Iz04uaHJceBmS+qpjv2JkIHNVcuOrM+YHwZOmJGBXI00mdUXEq65HTH"
    },
    "cluster_js": {
        "url": "https://unpkg.com/leaflet.markercluster@1.5.3/dist/leaflet.markercluster.js",
        "integrity": "sha384-eXVCORTRlv4FUUgS/xmOyr66XBVraen8ATNLMESp92FKXLAMiKkerixTiBvXriZr"
    }
}
