import asyncio
import json

from sqlalchemy import select, func

from app.config import settings
from app.database import engine, SessionLocal
from app.models import (
    ActivityLog,
    AppAlert,
    Base,
    Dataset,
    DownloadRecord,
    FileRecord,
    User,
)


# ============================================================
# DATABASE LOCATION
# ============================================================

DB_TARGET = settings.database_url


# ============================================================
# IMPORTANT
# ============================================================
#
# NEVER use drop_all() during a normal seed.
#
# Existing records must survive:
#
#   python seed.py
#
# If you intentionally want to destroy everything:
#
#   python seed.py --reset
#
# ============================================================


# ============================================================
# YOUR EXISTING DATASET LIST
# ============================================================
#
# IMPORTANT:
# Keep your existing 30 Dataset(...) objects here.
#
# The code you already have can be pasted directly into this
# list without changing the Dataset fields.
#
# Example:
#
# datasets = [
#     Dataset(...),
#     Dataset(...),
#     ...
#     Dataset(...),
# ]
#
# DO NOT recreate them with different IDs.
#
# ============================================================


def get_datasets():
    """
    Return all 30 research datasets.
    """

    return [
        Dataset(
            id="ds-001",
            slug="indian-meteorological-rainfall-surface-temperature",
            name="Indian Meteorological Rainfall & Surface Temperature (2000-2025)",
            description=(
                "Gridded daily precipitation, minimum/maximum temperature, "
                "and relative humidity datasets spanning Indian subcontinent "
                "river basins."
            ),
            size="14.8 GB",
            size_bytes=15891374080,
            format="NetCDF4 / CSV",
            time_period="Jan 2000 – Dec 2025",
            spatial_domain="India Subcontinent (8°N-37°N, 68°E-97°E)",
            source="India Meteorological Department (IMD)",
            availability="Institutional Node",
            checksum="a8f5f167f44f4964e6c998dee827110c",
            category="Meteorology",
            tags_json=json.dumps(
                ["rainfall", "climate", "temperature", "imd"]
            ),
            existing_copy_json=json.dumps({
                "hasCopy": True,
                "downloadedBy": "Institutional Researcher (CS Dept)",
                "userEmail": "user@ddas.in",
                "location": "HPC Server Node-04 (HPC Lab, Room 302)",
                "timestamp": "2026-07-14 11:24:00",
                "similarityScore": 99.4,
            }),
        ),

        Dataset(
            id="ds-002",
            slug="national-highway-traffic-sensor-micro-density-video-benchmark",
            name="National Highway Traffic Sensor Micro-Density Video Benchmark",
            description=(
                "High-resolution annotated video streams and vehicle "
                "trajectory logs captured across major national expressways "
                "for autonomous driving evaluation."
            ),
            size="42.5 GB",
            size_bytes=45634027520,
            format="MP4 / HDF5 / JSON",
            time_period="2024 – 2025",
            spatial_domain="NH-48 & Yamuna Expressway (Multi-Camera)",
            source="National Highways Authority of India (NHAI)",
            availability="Public Open Data",
            checksum="3b7b4d1c92a6b28f7311e9a2c345d901",
            category="Computer Vision",
            tags_json=json.dumps(
                ["traffic", "autonomous", "vision", "video"]
            ),
            existing_copy_json=json.dumps({
                "hasCopy": True,
                "downloadedBy": "System Administrator (IT Lab)",
                "userEmail": "admin@ddas.in",
                "location": "Vision & Perception Storage Array (Lab 108)",
                "timestamp": "2026-08-02 16:45:10",
                "similarityScore": 98.8,
            }),
        ),

        Dataset(
            id="ds-003",
            slug="sentinel-2-multispectral-land-cover-vegetation-index",
            name="Sentinel-2 Multispectral Land Cover & Vegetation Index (Pan-India)",
            description=(
                "Level-2A atmospherically corrected surface reflectance "
                "tile mosaic for agricultural crop health analysis and "
                "urban sprawl mapping."
            ),
            size="85.2 GB",
            size_bytes=91482087424,
            format="GeoTIFF / Cloud-Optimized GeoTIFF",
            time_period="Kharif & Rabi Seasons (2023–2025)",
            spatial_domain="Selected 45 Agricultural Districts, India",
            source="Copernicus Open Access Hub / ESA",
            availability="Institutional Node",
            checksum="7e9a2b5c4d1e8f3a6b0c9d8e7f1a2b3c",
            category="Remote Sensing",
            tags_json=json.dumps(
                ["gis", "satellite", "sentinel", "agriculture"]
            ),
            existing_copy_json=None,
        ),

        Dataset(
            id="ds-004",
            slug="genome-wide-association-study-gwas-indian-population-variant-catalog",
            name="Genome-Wide Association Study (GWAS) Indian Population Variant Catalog",
            description=(
                "Whole genome sequence variation variant call format "
                "(VCF) files representing 10,000 deep-sequenced samples "
                "across diverse demographic groups."
            ),
            size="120.4 GB",
            size_bytes=129277000000,
            format="VCF.GZ / BAM Index",
            time_period="2022 – 2025",
            spatial_domain="National Genome Repository",
            source="Institute of Genomics & Integrative Biology (IGIB)",
            availability="Restricted Access",
            checksum="9d8c7b6a5f4e3d2c1b0a9f8e7d6c5b4a",
            category="Genomics",
            tags_json=json.dumps(
                ["genomics", "bioinformatics", "dna", "health"]
            ),
            existing_copy_json=None,
        ),

        Dataset(
            id="ds-005",
            slug="rbi-financial-time-series-banking-system-macroeconomic-indicators",
            name="RBI Financial Time Series & Banking System Macroeconomic Indicators",
            description=(
                "High-frequency transaction trends, inter-bank liquidity "
                "indices, and quarterly credit default rate metrics."
            ),
            size="3.6 GB",
            size_bytes=3865470566,
            format="Parquet / CSV",
            time_period="Q1 2010 – Q4 2025",
            spatial_domain="National (India Banking Sector)",
            source="Reserve Bank of India Database on Indian Economy",
            availability="Public Open Data",
            checksum="1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d",
            category="Economics & Finance",
            tags_json=json.dumps(
                ["finance", "rbi", "banking", "macroeconomics"]
            ),
            existing_copy_json=json.dumps({
                "hasCopy": True,
                "downloadedBy": "Institutional Researcher (CS Dept)",
                "userEmail": "user@ddas.in",
                "location": "Analytics Cluster Node-01",
                "timestamp": "2026-08-11 09:12:30",
                "similarityScore": 97.2,
            }),
        ),

        Dataset(
            id="ds-006",
            slug="large-hadron-collider-lhc-particle-collision-event-logs",
            name="Large Hadron Collider (LHC) High-Luminosity Particle Collision Event Logs",
            description=(
                "Raw muon track sensor readings and calorimeter energy "
                "deposition traces for Higgs Boson decay channel analysis."
            ),
            size="450.0 GB",
            size_bytes=483183820800,
            format="ROOT / HDF5",
            time_period="Run 3 (2022-2025)",
            spatial_domain="CERN Open Data Portal",
            source="CERN / CMS Detector Collaboration",
            availability="Institutional Node",
            checksum="f5e4d3c2b1a09f8e7d6c5b4a3f2e1d0c",
            category="Physics",
            tags_json=json.dumps(
                ["cern", "physics", "particles", "hpc"]
            ),
            existing_copy_json=None,
        ),

        Dataset(
            id="ds-007",
            slug="indian-urban-air-quality-index-particulate-matter-micro-sensor-grid",
            name="Indian Urban Air Quality Index & Particulate Matter Micro-Sensor Grid",
            description=(
                "Minute-by-minute PM2.5, PM10, NOx, and ozone readings "
                "deployed across 12 major metro corridors."
            ),
            size="18.2 GB",
            size_bytes=19541573632,
            format="CSV / JSON",
            time_period="2021 - 2025",
            spatial_domain="Delhi NCR, Mumbai, Bengaluru, Hyderabad",
            source="Central Pollution Control Board (CPCB)",
            availability="Public Open Data",
            checksum="8a7b6c5d4e3f2a1b0c9d8e7f6a5b4c3d",
            category="Environmental Science",
            tags_json=json.dumps(
                ["airquality", "pollution", "sensors", "cpcb"]
            ),
            existing_copy_json=json.dumps({
                "hasCopy": True,
                "downloadedBy": "Dr. Aris Thorne (Civil Dept)",
                "userEmail": "researcher2@ddas.in",
                "location": "Environmental Fluid Dynamics Lab Server",
                "timestamp": "2026-08-05 14:10:00",
                "similarityScore": 96.5,
            }),
        ),

        Dataset(
            id="ds-008",
            slug="brain-mri-3d-volumetric-segmentation-tumor-annotation-corpus",
            name="Brain MRI 3D Volumetric Segmentation & Tumor Annotation Corpus",
            description=(
                "Multi-parametric magnetic resonance imaging "
                "(t1w, t2w, flair) with expert radiologist tumor masks."
            ),
            size="64.0 GB",
            size_bytes=68719476736,
            format="DICOM / NIfTI",
            time_period="2020 - 2025",
            spatial_domain="Medical AI Repository (3,500 Patients)",
            source="TCIA / National Cancer Institute",
            availability="Institutional Node",
            checksum="2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f",
            category="Medical Imaging",
            tags_json=json.dumps(
                ["medical", "mri", "dicom", "cancer", "ai"]
            ),
            existing_copy_json=None,
        ),

        Dataset(
            id="ds-009",
            slug="indic-speech-corpus-multi-lingual-acoustic-audio-benchmark",
            name="Indic Speech Corpus Multi-Lingual Acoustic Audio Benchmark",
            description=(
                "10,000 hours of continuous speech audio paired with "
                "phonetic transcriptions in 22 official Indian languages."
            ),
            size="155.0 GB",
            size_bytes=166429982720,
            format="FLAC / TSV",
            time_period="2023 - 2025",
            spatial_domain="All India Language Grid",
            source="Bhashini Language Translation Mission",
            availability="Institutional Node",
            checksum="b1c2d3e4f5a67890123456789abcdef0",
            category="NLP & Audio",
            tags_json=json.dumps(
                ["speech", "audio", "indic", "nlp", "ai"]
            ),
            existing_copy_json=None,
        ),

        Dataset(
            id="ds-010",
            slug="smart-power-grid-load-flow-phasor-measurement-unit-time-series",
            name="Smart Power Grid Load Flow & Phasor Measurement Unit Time Series",
            description=(
                "Synchronized phasor measurements (voltage magnitude, "
                "phase angle, frequency) collected at 50 Hz from regional "
                "transmission grids."
            ),
            size="28.4 GB",
            size_bytes=30494261248,
            format="Parquet / HDF5",
            time_period="2023 - 2025",
            spatial_domain="Southern & Western Regional Grids",
            source="Power Grid Corporation of India (POWERGRID)",
            availability="Restricted Access",
            checksum="c9b8a7f6e5d4c3b2a10987654321fedc",
            category="Electrical Engineering",
            tags_json=json.dumps(
                ["powergrid", "electrical", "pmu", "smartgrid"]
            ),
            existing_copy_json=json.dumps({
                "hasCopy": True,
                "downloadedBy": "Dr. Rajesh Verma (Electrical Dept)",
                "userEmail": "rajesh.verma@ddas.in",
                "location": "High-Voltage Power Simulation Lab (Node-02)",
                "timestamp": "2026-08-10 18:30:15",
                "similarityScore": 99.1,
            }),
        ),

        Dataset(
            id="ds-011",
            slug="isro-chandrayaan-lunar-surface-radar-spectrometry-data",
            name="ISRO Chandrayaan Lunar Surface Radar Spectrometry & Mineralogy Data",
            description=(
                "High-resolution synthetic aperture radar (SAR) and "
                "infrared imaging of lunar polar regions for water-ice "
                "identification."
            ),
            size="92.0 GB",
            size_bytes=98784247808,
            format="PDS4 / GeoTIFF",
            time_period="2023 - 2025",
            spatial_domain="Lunar South Pole (80°S-90°S)",
            source="Indian Space Research Organisation (ISRO / ISSDC)",
            availability="Restricted Access",
            checksum="e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b6",
            category="Space & Astrophysics",
            tags_json=json.dumps(
                ["isro", "space", "lunar", "radar", "astronomy"]
            ),
            existing_copy_json=None,
        ),

        Dataset(
            id="ds-012",
            slug="covid19-epidemiological-surveillance-icu-bed-allocation-records",
            name="COVID-19 Epidemiological Surveillance & ICU Bed Allocation Records",
            description=(
                "Anonymized patient intake timeline, oxygen consumption "
                "rate, and epidemiological transmission velocity indicators."
            ),
            size="5.2 GB",
            size_bytes=5583457484,
            format="CSV / SQLite",
            time_period="2020 - 2023",
            spatial_domain="National Health Data Portal",
            source="Indian Council of Medical Research (ICMR)",
            availability="Public Open Data",
            checksum="3f4e5d6c7b8a90123456789abcdef012",
            category="Public Health",
            tags_json=json.dumps(
                ["health", "icmr", "covid", "epidemiology"]
            ),
            existing_copy_json=json.dumps({
                "hasCopy": True,
                "downloadedBy": "Prof. Priya Sharma (Bioinformatics)",
                "userEmail": "priya.sharma@ddas.in",
                "location": "Genomics & Bio-Modeling Server",
                "timestamp": "2026-08-01 11:05:40",
                "similarityScore": 95.0,
            }),
        ),

        Dataset(
            id="ds-013",
            slug="deep-learning-llm-multimodal-pre-training-crawl-code-tokens",
            name="Deep Learning LLM Multimodal Pre-Training Crawl & Code Tokens",
            description=(
                "Cleaned, deduplicated 1.2 trillion token pre-training "
                "corpus spanning open source code repositories, scientific "
                "papers, and multi-lingual web text."
            ),
            size="680.0 GB",
            size_bytes=730144440320,
            format="Parquet / JSONL.GZ",
            time_period="2024 - 2026",
            spatial_domain="Global Open Web & GitHub Code Repositories",
            source="AI Research Consortium",
            availability="Institutional Node",
            checksum="7f6e5d4c3b2a10987654321abcdef012",
            category="AI / Large Language Models",
            tags_json=json.dumps(
                ["llm", "ai", "pretraining", "nlp", "code"]
            ),
            existing_copy_json=None,
        ),

        Dataset(
            id="ds-014",
            slug="structural-integrity-seismic-strain-sensor-signals",
            name="Structural Integrity & Seismic Strain Sensor Signals (Major Bridges & Dams)",
            description=(
                "High-frequency accelerometer and strain gauge time "
                "series during micro-seismic events across Tehri Dam "
                "and Chenab Bridge."
            ),
            size="38.7 GB",
            size_bytes=41553818624,
            format="TDMS / HDF5",
            time_period="2022 - 2025",
            spatial_domain="Himalayan Seismic Belt (Zone V)",
            source="National Institute of Rock Mechanics (NIRM)",
            availability="Institutional Node",
            checksum="0a1b2c3d4e5f67890123456789abcdef",
            category="Civil Engineering",
            tags_json=json.dumps(
                ["seismic", "civil", "bridges", "sensors"]
            ),
            existing_copy_json=None,
        ),

        Dataset(
            id="ds-015",
            slug="quantum-computer-circuit-simulation-benchmark-qubit-decoherence-traces",
            name="Quantum Computer Circuit Simulation Benchmark & Qubit Decoherence Traces",
            description=(
                "Quantum state tomography density matrices and decoherence "
                "noise profiles for 100-qubit superconducting quantum "
                "processor simulations."
            ),
            size="48.9 GB",
            size_bytes=52509179904,
            format="HDF5 / NumPy",
            time_period="2025 - 2026",
            spatial_domain="National Quantum Computing Mission Lab",
            source="TIFR Center for Quantum Hardware",
            availability="Restricted Access",
            checksum="5e4d3c2b1a0987654321fedcba987654",
            category="Quantum Computing",
            tags_json=json.dumps(
                ["quantum", "physics", "qubits", "simulation"]
            ),
            existing_copy_json=json.dumps({
                "hasCopy": True,
                "downloadedBy": "Dr. Rajesh Verma (Electrical Dept)",
                "userEmail": "rajesh.verma@ddas.in",
                "location": "Quantum Compute Cluster (Lab 305)",
                "timestamp": "2026-08-13 17:40:50",
                "similarityScore": 98.2,
            }),
        ),

        Dataset(
            id="ds-016",
            slug="national-education-longitudinal-study-student-performance-india",
            name="National Education Longitudinal Study & Student Performance Benchmark (India)",
            description=(
                "Multi-year academic performance metrics, attendance records, "
                "and standardized test scores across 2,400 government and "
                "private schools."
            ),
            size="6.8 GB",
            size_bytes=7301444403,
            format="CSV / Parquet",
            time_period="2018 – 2025",
            spatial_domain="28 States & 8 Union Territories",
            source="Ministry of Education / NCERT",
            availability="Public Open Data",
            checksum="a1b2c3d4e5f678901234567890123456",
            category="Education & Social Science",
            tags_json=json.dumps(["education", "longitudinal", "students", "ncert"]),
            existing_copy_json=None,
        ),

        Dataset(
            id="ds-017",
            slug="indian-ocean-tsunami-wave-height-coastal-inundation-simulation",
            name="Indian Ocean Tsunami Wave Height & Coastal Inundation Simulation Archive",
            description=(
                "High-resolution bathymetry-coupled tsunami propagation models "
                "for Andaman-Nicobar and eastern coastal corridors."
            ),
            size="22.1 GB",
            size_bytes=23729462476,
            format="NetCDF / GeoTIFF",
            time_period="2004 – 2025",
            spatial_domain="Bay of Bengal & Arabian Sea Coastlines",
            source="INCOIS / IIT Madras Ocean Engineering Lab",
            availability="Institutional Node",
            checksum="b2c3d4e5f6a789012345678901234567",
            category="Oceanography",
            tags_json=json.dumps(["tsunami", "ocean", "coastal", "simulation"]),
            existing_copy_json=json.dumps({
                "hasCopy": True,
                "downloadedBy": "Dr. Aris Thorne (Civil Dept)",
                "userEmail": "researcher2@ddas.in",
                "location": "Coastal Hazard Modeling Server",
                "timestamp": "2026-07-28 13:20:00",
                "similarityScore": 94.7,
            }),
        ),

        Dataset(
            id="ds-018",
            slug="agricultural-soil-moisture-ndvi-crop-yield-prediction-corpus",
            name="Agricultural Soil Moisture, NDVI & Crop Yield Prediction Corpus",
            description=(
                "Weekly soil moisture probes, normalized difference vegetation "
                "index rasters, and district-level yield statistics for major "
                "food crops."
            ),
            size="31.5 GB",
            size_bytes=33822867456,
            format="GeoTIFF / CSV",
            time_period="2019 – 2025",
            spatial_domain="Punjab, Haryana, Maharashtra, Karnataka",
            source="ICAR / Mahalanobis National Crop Forecast Centre",
            availability="Institutional Node",
            checksum="c3d4e5f6a7b890123456789012345678",
            category="Agriculture",
            tags_json=json.dumps(["agriculture", "ndvi", "soil", "yield"]),
            existing_copy_json=None,
        ),

        Dataset(
            id="ds-019",
            slug="indian-railways-passenger-flow-timetable-optimization-logs",
            name="Indian Railways Passenger Flow & Timetable Optimization Logs",
            description=(
                "Station-level passenger boarding/alighting counts, train "
                "delay propagation traces, and route utilization indices."
            ),
            size="9.4 GB",
            size_bytes=10093108428,
            format="CSV / JSON",
            time_period="2020 – 2025",
            spatial_domain="Golden Quadrilateral & Suburban Networks",
            source="Indian Railways / CRIS",
            availability="Restricted Access",
            checksum="d4e5f6a7b8c901234567890123456789",
            category="Transportation",
            tags_json=json.dumps(["railways", "transport", "optimization", "mobility"]),
            existing_copy_json=None,
        ),

        Dataset(
            id="ds-020",
            slug="microfinance-credit-risk-loan-repayment-behavior-india",
            name="Microfinance Credit Risk & Loan Repayment Behavior Dataset (India)",
            description=(
                "Anonymized loan disbursement records, repayment schedules, "
                "and default indicators for rural self-help group lending."
            ),
            size="2.1 GB",
            size_bytes=2254857830,
            format="Parquet / CSV",
            time_period="2015 – 2025",
            spatial_domain="Eastern & Central India (12 States)",
            source="NABARD / Regional Rural Banks Consortium",
            availability="Restricted Access",
            checksum="e5f6a7b8c9d012345678901234567890",
            category="Economics & Finance",
            tags_json=json.dumps(["microfinance", "credit", "banking", "rural"]),
            existing_copy_json=json.dumps({
                "hasCopy": True,
                "downloadedBy": "Institutional Researcher (CS Dept)",
                "userEmail": "user@ddas.in",
                "location": "Econometrics Lab Storage",
                "timestamp": "2026-08-06 10:45:00",
                "similarityScore": 93.8,
            }),
        ),

        Dataset(
            id="ds-021",
            slug="wildlife-camera-trap-biodiversity-species-detection-india",
            name="Wildlife Camera Trap Biodiversity & Species Detection Archive (India)",
            description=(
                "Timestamped camera trap images with species labels for tiger, "
                "leopard, elephant, and ungulate populations in protected areas."
            ),
            size="56.3 GB",
            size_bytes=60447006720,
            format="JPEG / COCO JSON",
            time_period="2017 – 2025",
            spatial_domain="Western Ghats & Central Indian Landscape",
            source="Wildlife Institute of India (WII)",
            availability="Institutional Node",
            checksum="f6a7b8c9d0e123456789012345678901",
            category="Ecology & Wildlife",
            tags_json=json.dumps(["wildlife", "biodiversity", "camera-trap", "conservation"]),
            existing_copy_json=None,
        ),

        Dataset(
            id="ds-022",
            slug="cybersecurity-network-intrusion-traffic-flow-anomaly-corpus",
            name="Cybersecurity Network Intrusion & Traffic Flow Anomaly Corpus",
            description=(
                "Packet-level flow summaries, port scan signatures, and "
                "labeled intrusion events from institutional honeypot deployments."
            ),
            size="14.6 GB",
            size_bytes=15676962304,
            format="PCAP Summary / CSV",
            time_period="2023 – 2026",
            spatial_domain="National Academic Network (NKN)",
            source="CERT-In / Academic Cyber Range",
            availability="Restricted Access",
            checksum="a7b8c9d0e1f234567890123456789012",
            category="Cybersecurity",
            tags_json=json.dumps(["security", "intrusion", "network", "anomaly"]),
            existing_copy_json=json.dumps({
                "hasCopy": True,
                "downloadedBy": "System Administrator (IT Lab)",
                "userEmail": "admin@ddas.in",
                "location": "Security Operations Storage Vault",
                "timestamp": "2026-08-09 08:15:30",
                "similarityScore": 97.5,
            }),
        ),

        Dataset(
            id="ds-023",
            slug="indian-sign-language-video-gesture-recognition-benchmark",
            name="Indian Sign Language Video & Gesture Recognition Benchmark",
            description=(
                "Multi-signer ISL video recordings with 3D skeletal keypoints "
                "and gloss-level transcriptions for accessibility AI research."
            ),
            size="72.8 GB",
            size_bytes=78168104960,
            format="MP4 / JSON",
            time_period="2022 – 2025",
            spatial_domain="Delhi, Mumbai, Bengaluru Deaf Communities",
            source="AICTE / ISL Research Consortium",
            availability="Institutional Node",
            checksum="b8c9d0e1f2a345678901234567890123",
            category="Computer Vision",
            tags_json=json.dumps(["sign-language", "accessibility", "video", "gesture"]),
            existing_copy_json=None,
        ),

        Dataset(
            id="ds-024",
            slug="groundwater-aquifer-level-geophysical-resistivity-surveys",
            name="Groundwater Aquifer Level & Geophysical Resistivity Survey Data",
            description=(
                "Vertical electrical sounding profiles, borehole logs, and "
                "seasonal water table depth measurements across semi-arid zones."
            ),
            size="11.3 GB",
            size_bytes=12133282611,
            format="CSV / LAS",
            time_period="2016 – 2025",
            spatial_domain="Rajasthan, Gujarat, Telangana",
            source="Central Ground Water Board (CGWB)",
            availability="Public Open Data",
            checksum="c9d0e1f2a3b456789012345678901234",
            category="Hydrology",
            tags_json=json.dumps(["groundwater", "hydrology", "geophysics", "aquifer"]),
            existing_copy_json=None,
        ),

        Dataset(
            id="ds-025",
            slug="pharmaceutical-drug-discovery-molecular-binding-affinity-screen",
            name="Pharmaceutical Drug Discovery Molecular Binding Affinity Screen",
            description=(
                "High-throughput screening results for small-molecule inhibitors "
                "targeting tuberculosis and malaria protein structures."
            ),
            size="4.7 GB",
            size_bytes=5046586572,
            format="SDF / CSV",
            time_period="2021 – 2025",
            spatial_domain="National Drug Discovery Pipeline",
            source="CDRI Lucknow / Open Source Malaria Consortium",
            availability="Institutional Node",
            checksum="d0e1f2a3b4c567890123456789012345",
            category="Pharmacology",
            tags_json=json.dumps(["pharma", "drug-discovery", "molecular", "binding"]),
            existing_copy_json=json.dumps({
                "hasCopy": True,
                "downloadedBy": "Prof. Priya Sharma (Bioinformatics)",
                "userEmail": "priya.sharma@ddas.in",
                "location": "Molecular Dynamics Compute Node",
                "timestamp": "2026-07-30 15:55:00",
                "similarityScore": 96.1,
            }),
        ),

        Dataset(
            id="ds-026",
            slug="renewable-solar-wind-generation-forecast-grid-integration-logs",
            name="Renewable Solar-Wind Generation Forecast & Grid Integration Logs",
            description=(
                "Hourly solar irradiance, wind speed, turbine output, and "
                "forecast error metrics for hybrid renewable energy parks."
            ),
            size="19.6 GB",
            size_bytes=21045339750,
            format="Parquet / HDF5",
            time_period="2022 – 2025",
            spatial_domain="Rajasthan Solar Parks & Tamil Nadu Wind Corridors",
            source="MNRE / SECI Renewable Analytics Hub",
            availability="Institutional Node",
            checksum="e1f2a3b4c5d678901234567890123456",
            category="Energy",
            tags_json=json.dumps(["renewable", "solar", "wind", "energy"]),
            existing_copy_json=None,
        ),

        Dataset(
            id="ds-027",
            slug="archaeological-lidar-heritage-site-3d-point-cloud-reconstruction",
            name="Archaeological LiDAR Heritage Site 3D Point Cloud Reconstruction",
            description=(
                "Airborne LiDAR scans and photogrammetry meshes of UNESCO and "
                "ASI-protected monuments for digital preservation research."
            ),
            size="47.2 GB",
            size_bytes=50680672256,
            format="LAS / PLY / OBJ",
            time_period="2019 – 2025",
            spatial_domain="Hampi, Khajuraho, Ellora, Konark",
            source="Archaeological Survey of India (ASI)",
            availability="Public Open Data",
            checksum="f2a3b4c5d6e789012345678901234567",
            category="Archaeology & Heritage",
            tags_json=json.dumps(["lidar", "heritage", "archaeology", "3d"]),
            existing_copy_json=None,
        ),

        Dataset(
            id="ds-028",
            slug="flood-inundation-digital-elevation-model-hydrodynamic-modeling",
            name="Flood Inundation Digital Elevation Model & Hydrodynamic Modeling Data",
            description=(
                "1-m resolution DEM tiles, river discharge hydrographs, and "
                "2D flood extent simulations for monsoon flood forecasting."
            ),
            size="33.9 GB",
            size_bytes=36397901824,
            format="GeoTIFF / NetCDF",
            time_period="2020 – 2025",
            spatial_domain="Ganga-Brahmaputra-Meghna Basin",
            source="National Disaster Management Authority (NDMA)",
            availability="Institutional Node",
            checksum="a3b4c5d6e7f890123456789012345678",
            category="Disaster Management",
            tags_json=json.dumps(["flood", "dem", "hydrology", "disaster"]),
            existing_copy_json=json.dumps({
                "hasCopy": True,
                "downloadedBy": "Dr. Aris Thorne (Civil Dept)",
                "userEmail": "researcher2@ddas.in",
                "location": "Hydraulic Engineering Lab Array",
                "timestamp": "2026-08-12 09:30:00",
                "similarityScore": 95.4,
            }),
        ),

        Dataset(
            id="ds-029",
            slug="blockchain-transaction-ledger-smart-contract-audit-trails",
            name="Blockchain Transaction Ledger & Smart Contract Audit Trails",
            description=(
                "Anonymized on-chain transaction graphs, gas fee distributions, "
                "and verified smart contract bytecode hashes for DeFi research."
            ),
            size="8.5 GB",
            size_bytes=9126805504,
            format="JSONL / Parquet",
            time_period="2023 – 2026",
            spatial_domain="Global EVM-Compatible Networks",
            source="Blockchain Research Lab / IIT Consortium",
            availability="Institutional Node",
            checksum="b4c5d6e7f8a901234567890123456789",
            category="Blockchain & FinTech",
            tags_json=json.dumps(["blockchain", "defi", "smart-contract", "ledger"]),
            existing_copy_json=None,
        ),

        Dataset(
            id="ds-030",
            slug="national-census-demographic-migration-urbanization-indicators",
            name="National Census Demographic, Migration & Urbanization Indicators",
            description=(
                "District-level population pyramids, literacy rates, migration "
                "flows, and urban heat island correlation metrics."
            ),
            size="7.2 GB",
            size_bytes=7730941132,
            format="CSV / GeoJSON",
            time_period="2011 – 2025 (Projections)",
            spatial_domain="All India Districts (764 Districts)",
            source="Office of the Registrar General & Census Commissioner",
            availability="Public Open Data",
            checksum="c5d6e7f8a9b012345678901234567890",
            category="Demographics",
            tags_json=json.dumps(["census", "demographics", "migration", "urbanization"]),
            existing_copy_json=json.dumps({
                "hasCopy": True,
                "downloadedBy": "Institutional Researcher (CS Dept)",
                "userEmail": "user@ddas.in",
                "location": "Social Analytics Cluster Node-03",
                "timestamp": "2026-08-15 12:00:00",
                "similarityScore": 98.0,
            }),
        ),

        Dataset(
            id="ds-031",
            slug="open-access-scientific-publications-full-text-corpus-india",
            name="Open Access Scientific Publications Full-Text Corpus (India Research Output)",
            description=(
                "Peer-reviewed journal articles, conference proceedings, and "
                "preprint metadata with full-text PDF extracts from Indian "
                "research institutions (2015–2026)."
            ),
            size="12.4 GB",
            size_bytes=13314398617,
            format="PDF / JSON / CSV",
            time_period="2015 – 2026",
            spatial_domain="National Research Repository",
            source="Shodhganga / INFLIBNET / CSIR Open Access Portal",
            availability="Public Open Data",
            checksum="d6e7f8a9b0c123456789012345678901",
            category="Research Publications",
            tags_json=json.dumps(["publications", "pdf", "open-access", "research"]),
            existing_copy_json=None,
        ),

        Dataset(
            id="ds-032",
            slug="multi-format-institutional-file-benchmark-compare-corpus",
            name="Multi-Format Institutional File Benchmark & Compare Corpus",
            description=(
                "Reference bundle of paired CSV, TXT, PDF, and ZIP research "
                "files designed for duplicate-detection and cross-format "
                "fingerprint benchmarking in institutional repositories."
            ),
            size="1.8 GB",
            size_bytes=1932735283,
            format="CSV / TXT / PDF / ZIP",
            time_period="2024 – 2026",
            spatial_domain="DDAS Benchmark Lab",
            source="Central IT & Data Infrastructure",
            availability="Institutional Node",
            checksum="e7f8a9b0c1d234567890123456789012",
            category="Benchmark & Testing",
            tags_json=json.dumps(["benchmark", "csv", "pdf", "zip", "compare"]),
            existing_copy_json=json.dumps({
                "hasCopy": True,
                "downloadedBy": "System Administrator (IT Lab)",
                "userEmail": "admin@ddas.in",
                "location": "File Compare Benchmark Vault (Lab 110)",
                "timestamp": "2026-08-18 14:00:00",
                "similarityScore": 99.0,
            }),
        ),
    ]


# ============================================================
# USERS
# ============================================================

def get_users():

    return [
        User(
            id="usr-admin",
            full_name="System Administrator",
            email="admin@ddas.in",
            password_hash="Admin@12345",
            department="Central IT & Data Infrastructure",
            role="ADMIN",
            joined_date="2025-01-10",
        ),

        User(
            id="usr-regular",
            full_name="Institutional Researcher",
            email="user@ddas.in",
            password_hash="User@12345",
            department="Computer Science & Engineering",
            role="USER",
            joined_date="2025-02-15",
        ),

        User(
            id="usr-researcher2",
            full_name="Dr. Aris Thorne",
            email="researcher2@ddas.in",
            password_hash="Research@12345",
            department="Civil & Environmental Engineering",
            role="USER",
            joined_date="2025-03-01",
        ),

        User(
            id="usr-researcher3",
            full_name="Prof. Priya Sharma",
            email="priya.sharma@ddas.in",
            password_hash="Priya@12345",
            department="Bioinformatics & Genomics",
            role="USER",
            joined_date="2025-03-15",
        ),

        User(
            id="usr-researcher4",
            full_name="Dr. Rajesh Verma",
            email="rajesh.verma@ddas.in",
            password_hash="Rajesh@12345",
            department="Electrical & Quantum Engineering",
            role="USER",
            joined_date="2025-04-02",
        ),
    ]


# ============================================================
# SEED DATABASE
# ============================================================

async def seed(reset=False):

    print()
    print("=" * 60)
    print("DDAS DATABASE SEED")
    print("=" * 60)
    print(f"Database: {DB_TARGET}")
    print()

    # --------------------------------------------------------
    # RESET ONLY WHEN EXPLICITLY REQUESTED
    # --------------------------------------------------------

    async with engine.begin() as conn:

        if reset:
            print("WARNING: RESET MODE")
            print("Deleting existing database tables...")

            await conn.run_sync(Base.metadata.drop_all)

        print("Creating database tables...")
        await conn.run_sync(Base.metadata.create_all)

    # --------------------------------------------------------
    # INSERT DATA
    # --------------------------------------------------------

    async with SessionLocal() as session:

        # ----------------------------------------------------
        # USERS
        # ----------------------------------------------------

        print("Checking users...")

        existing_users = (
            await session.execute(
                select(User.id)
            )
        ).scalars().all()

        existing_user_ids = set(existing_users)

        users_to_add = [
            user
            for user in get_users()
            if user.id not in existing_user_ids
        ]

        if users_to_add:
            session.add_all(users_to_add)
            print(f"Adding {len(users_to_add)} users...")
        else:
            print("Users already exist.")

        # ----------------------------------------------------
        # DATASETS
        # ----------------------------------------------------

        print("Checking datasets...")

        existing_dataset_ids = (
            await session.execute(
                select(Dataset.id)
            )
        ).scalars().all()

        existing_dataset_ids = set(existing_dataset_ids)

        all_datasets = get_datasets()

        datasets_to_add = [
            dataset
            for dataset in all_datasets
            if dataset.id not in existing_dataset_ids
        ]

        if datasets_to_add:
            session.add_all(datasets_to_add)
            print(
                f"Adding {len(datasets_to_add)} datasets..."
            )
        else:
            print("Datasets already exist.")

        # ----------------------------------------------------
        # COMMIT
        # ----------------------------------------------------

        print("Committing changes...")

        await session.commit()

        # ----------------------------------------------------
        # VERIFY
        # ----------------------------------------------------

        dataset_count = (
            await session.execute(
                select(func.count(Dataset.id))
            )
        ).scalar_one()

        user_count = (
            await session.execute(
                select(func.count(User.id))
            )
        ).scalar_one()

        print()
        print("=" * 60)
        print("DATABASE VERIFICATION")
        print("=" * 60)
        print(f"Users:    {user_count}")
        print(f"Datasets: {dataset_count}")
        print(f"Database: {DB_TARGET}")
        print("=" * 60)

        if dataset_count == 0:
            print()
            print("ERROR: DATASET COUNT IS 0")
            print("The Dataset model/list was not inserted.")
        else:
            print()
            print(
                f"SUCCESS: {dataset_count} dataset rows are present."
            )

    await engine.dispose()


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    import sys

    reset = "--reset" in sys.argv

    asyncio.run(seed(reset=reset))