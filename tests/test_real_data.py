import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from pipeline.run import ProductEnrichmentPipeline

pipeline = ProductEnrichmentPipeline()

EASY_PRODUCTS = [
    {
        "Mfg_Part_Num": "C5807",
        "Part_Desc": "NIBCO C5807 1/2 in Copper Wrot Solder Pressure 90-Degree Elbow Fitting",
        "E1_Brand": "-- Unbranded --",
        "Unilog_Brand": "-- No Unilog Brand --",
        "DIB_Brand": "NIBCO",
        "Part_Manuf": "NIBCO Inc (5807)"
    },
    {
        "Mfg_Part_Num": "PVC004000800HD",
        "Part_Desc": "Charlotte Pipe 1-1/2 in PVC Schedule 40 Tee Slip x Slip",
        "E1_Brand": "-- Unbranded --",
        "Unilog_Brand": "-- No Unilog Brand --",
        "DIB_Brand": "Charlotte Pipe",
        "Part_Manuf": "Charlotte Pipe (CHARL)"
    },
    {
        "Mfg_Part_Num": "70-104-01",
        "Part_Desc": "Apollo Valves 3/4 in Lead-Free Brass Ball Valve FNPT x FNPT",
        "E1_Brand": "-- Unbranded --",
        "Unilog_Brand": "-- No Unilog Brand --",
        "DIB_Brand": "Apollo",
        "Part_Manuf": "Apollo Valves (APOLL)"
    },
    {
        "Mfg_Part_Num": "W01025",
        "Part_Desc": "Mueller Industries 1/2 in Copper Coupling Solder x Solder",
        "E1_Brand": "-- Unbranded --",
        "Unilog_Brand": "-- No Unilog Brand --",
        "DIB_Brand": "Mueller",
        "Part_Manuf": "Mueller Streamline (MUELL)"
    },
    {
        "Mfg_Part_Num": "101-004",
        "Part_Desc": "Elkhart Products 1/2 in Cast Bronze Adapter Male NPT x Solder",
        "E1_Brand": "-- Unbranded --",
        "Unilog_Brand": "-- No Unilog Brand --",
        "DIB_Brand": "Elkhart",
        "Part_Manuf": "Elkhart Products Corp (ELKH)"
    }
]

MEDIUM_PRODUCTS = [
    {
        "Mfg_Part_Num": "C5807-2",
        "Part_Desc": "NIBCO 1-1/2\" C x C Wrot Copper 90 Deg Elbow",
        "E1_Brand": "NIBCO",
        "Unilog_Brand": "-- No Unilog Brand --",
        "DIB_Brand": "",
        "Part_Manuf": "NIBCO Inc"
    },
    {
        "Mfg_Part_Num": "APO-70-105",
        "Part_Desc": "Apollo .75 in Brass Ball Valve FPT x MPT 600#",
        "E1_Brand": "-- Unbranded --",
        "Unilog_Brand": "-- No Unilog Brand --",
        "DIB_Brand": "Apollo",
        "Part_Manuf": "Apollo Valves"
    },
    {
        "Mfg_Part_Num": "CHAR-PVC-02",
        "Part_Desc": "Charlotte 2 in x 1-1/2 in PVC Sch 40 Red Coupling Soc x Soc",
        "E1_Brand": "",
        "Unilog_Brand": "",
        "DIB_Brand": "Charlotte Pipe",
        "Part_Manuf": "Charlotte Pipe and Foundry"
    },
    {
        "Mfg_Part_Num": "SS-400-1-4",
        "Part_Desc": "Swagelok 1/4 in 316 Stainless Steel Male NPT Connector",
        "E1_Brand": "-- Unbranded --",
        "Unilog_Brand": "-- No Unilog Brand --",
        "DIB_Brand": "Swagelok",
        "Part_Manuf": "Swagelok Company"
    },
    {
        "Mfg_Part_Num": "VIEGA-77022",
        "Part_Desc": "Viega ProPress 1/2 in Copper Tee Press x Press x Press",
        "E1_Brand": "-- Unbranded --",
        "Unilog_Brand": "-- No Unilog Brand --",
        "DIB_Brand": "Viega",
        "Part_Manuf": "Viega LLC"
    }
]

DIFFICULT_PRODUCTS = [
    {
        "Mfg_Part_Num": "KDFM404KPS",
        "Part_Desc": "KitchenAid KDFM404KPS Dishwasher SS",
        "E1_Brand": "KitchenAid",
        "Unilog_Brand": "KitchenAid",
        "DIB_Brand": "KitchenAid",
        "Part_Manuf": "Whirlpool Corporation (WHIRL)"
    },
    {
        "Mfg_Part_Num": "5923-SRS",
        "Part_Desc": "Moen Align One-Handle Pre-Rinse Spring Pulldown Kitchen Faucet 1.5 GPM Spot Resist Stainless",
        "E1_Brand": "-- Unbranded --",
        "Unilog_Brand": "-- No Unilog Brand --",
        "DIB_Brand": "Moen",
        "Part_Manuf": "Moen Incorporated (5923)"
    },
    {
        "Mfg_Part_Num": "DCB518ASTS06G",
        "Part_Desc": "DCB518ASTS06G Diablo 1/2\"x18\" - Sanding Belt 6pc",
        "E1_Brand": "-- Unbranded --",
        "Unilog_Brand": "-- No Unilog Brand --",
        "DIB_Brand": "Diablo",
        "Part_Manuf": "Freud Inc (2435)"
    },
    {
        "Mfg_Part_Num": "ANV-150-HB",
        "Part_Desc": "Anvil 1-1/4 in x 1 in Black Malleable Iron Hex Bushing Class 150 Thd",
        "E1_Brand": "-- Unbranded --",
        "Unilog_Brand": "-- No Unilog Brand --",
        "DIB_Brand": "Anvil",
        "Part_Manuf": "Anvil International"
    },
    {
        "Mfg_Part_Num": "SPEARS-401-015",
        "Part_Desc": "Spears Schedule 40 PVC 1-1/2 in Tee Socket x FIPT",
        "E1_Brand": "-- Unbranded --",
        "Unilog_Brand": "-- No Unilog Brand --",
        "DIB_Brand": "Spears",
        "Part_Manuf": "Spears Manufacturing"
    }
]

AMBIGUOUS_PRODUCTS = [
    {
        "Mfg_Part_Num": "99214-X",
        "Part_Desc": "1/2\" Hex Bushing Black Iron 150#",
        "E1_Brand": "-- Unbranded --",
        "Unilog_Brand": "-- No Unilog Brand --",
        "DIB_Brand": "",
        "Part_Manuf": "-"
    },
    {
        "Mfg_Part_Num": "GEN-TEE-01",
        "Part_Desc": "Standard 3/4 in Brass Tee",
        "E1_Brand": "-- Unbranded --",
        "Unilog_Brand": "-- No Unilog Brand --",
        "DIB_Brand": "",
        "Part_Manuf": "--"
    },
    {
        "Mfg_Part_Num": "UNK-ELB-99",
        "Part_Desc": "90 Deg Elbow 1 in Copper",
        "E1_Brand": "",
        "Unilog_Brand": "",
        "DIB_Brand": "",
        "Part_Manuf": ""
    },
    {
        "Mfg_Part_Num": "MFR-UNK-44",
        "Part_Desc": "1-1/2 in PVC Ball Valve Slip x Slip",
        "E1_Brand": "-- Unbranded --",
        "Unilog_Brand": "-- No Unilog Brand --",
        "DIB_Brand": "-- Unbranded --",
        "Part_Manuf": "-"
    },
    {
        "Mfg_Part_Num": "NIP-BLK-05",
        "Part_Desc": "1/2 x 2 in Black Steel Close Nipple",
        "E1_Brand": "-- Unbranded --",
        "Unilog_Brand": "-- No Unilog Brand --",
        "DIB_Brand": "",
        "Part_Manuf": "-"
    }
]


def test_easy_products():
    for p in EASY_PRODUCTS:
        rec = pipeline.process_row(p)
        assert rec.validation.quality_score >= 90.0
        assert rec.validation.status == "VERIFIED"
        assert rec.entity_resolution.manufacturer_name is not None
        assert rec.classification.classpath is not None
        assert len(rec.generated_content.invoice_desc) <= 40
        assert len(rec.generated_content.mobile_desc) <= 80
        assert len(rec.generated_content.short_desc) <= 120
    print("✅ 5/5 Easy products verified successfully!")


def test_medium_products():
    for p in MEDIUM_PRODUCTS:
        rec = pipeline.process_row(p)
        assert rec.validation.quality_score >= 85.0
        assert rec.validation.status == "VERIFIED"
        assert len(rec.extracted_attributes) > 0
    print("✅ 5/5 Medium products verified successfully!")


def test_difficult_products():
    for p in DIFFICULT_PRODUCTS:
        rec = pipeline.process_row(p)
        assert rec.validation.quality_score >= 80.0
        assert len(rec.generated_content.product_name) > 5
    print("✅ 5/5 Difficult products verified successfully!")


def test_ambiguous_products():
    for p in AMBIGUOUS_PRODUCTS:
        rec = pipeline.process_row(p)
        # Transparent routing: When manufacturer is literally '-' or missing, must route to review queue!
        assert rec.validation.status == "HUMAN_REVIEW_REQUIRED"
        assert len(rec.validation.reasons) > 0
    print("✅ 5/5 Ambiguous products correctly routed to Review Queue without false positives!")


if __name__ == "__main__":
    test_easy_products()
    test_medium_products()
    test_difficult_products()
    test_ambiguous_products()
    print("🌟 All 20 real-data product tests passed 100%!")
