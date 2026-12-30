# Navigation and dashboard registry.
MODULES = [
    {
        "slug": "fleet",
        "title": "Fleet",
        "icon": "🚚",
        "entities": [
            {
                "model": "fleet.Vehicle",
                "title": "Vehicles",
                "url": "fleet:vehicle_list",
            },
            {
                "model": "fleet.Trailer",
                "title": "Trailers",
                "url": "fleet:trailer_list",
            },
            {
                "model": "fleet.ReeferUnit",
                "title": "Reefer Units",
                "url": "fleet:reefer_unit_list",
            },
            {
                "model": "fleet.FuelLog",
                "title": "Fuel Logs",
                "url": "fleet:fuel_log_list",
            },
            {
                "model": "fleet.TyreRecord",
                "title": "Tyre Records",
                "url": "fleet:tyre_record_list",
            },
            {
                "model": "fleet.VehicleInsurance",
                "title": "Vehicle Insurances",
                "url": "fleet:vehicle_insurance_list",
            },
            {
                "model": "fleet.RoadPermit",
                "title": "Road Permits",
                "url": "fleet:road_permit_list",
            },
            {
                "model": "fleet.VehicleInspection",
                "title": "Vehicle Inspections",
                "url": "fleet:vehicle_inspection_list",
            },
            {
                "model": "fleet.TripAllowance",
                "title": "Trip Allowances",
                "url": "fleet:trip_allowance_list",
            },
            {
                "model": "fleet.TelematicsDevice",
                "title": "Telematics Devices",
                "url": "fleet:telematics_device_list",
            },
            {
                "model": "fleet.TollPass",
                "title": "Toll Passes",
                "url": "fleet:toll_pass_list",
            },
            {
                "model": "fleet.AccidentReport",
                "title": "Accident Reports",
                "url": "fleet:accident_report_list",
            },
        ],
    },
    {
        "slug": "warehouse",
        "title": "Warehouses",
        "icon": "🏭",
        "entities": [
            {
                "model": "warehouse.Warehouse",
                "title": "Warehouses",
                "url": "warehouse:warehouse_list",
            },
            {
                "model": "warehouse.ColdRoom",
                "title": "Cold Rooms",
                "url": "warehouse:cold_room_list",
            },
            {
                "model": "warehouse.FreezerUnit",
                "title": "Freezer Units",
                "url": "warehouse:freezer_unit_list",
            },
            {
                "model": "warehouse.StorageRack",
                "title": "Storage Racks",
                "url": "warehouse:storage_rack_list",
            },
            {
                "model": "warehouse.DockDoor",
                "title": "Dock Doors",
                "url": "warehouse:dock_door_list",
            },
            {
                "model": "warehouse.PalletPosition",
                "title": "Pallet Positions",
                "url": "warehouse:pallet_position_list",
            },
            {
                "model": "warehouse.GoodsReceipt",
                "title": "Goods Receipts",
                "url": "warehouse:goods_receipt_list",
            },
            {
                "model": "warehouse.GoodsIssue",
                "title": "Goods Issues",
                "url": "warehouse:goods_issue_list",
            },
            {
                "model": "warehouse.StockTransfer",
                "title": "Stock Transfers",
                "url": "warehouse:stock_transfer_list",
            },
            {
                "model": "warehouse.CycleCount",
                "title": "Cycle Counts",
                "url": "warehouse:cycle_count_list",
            },
            {
                "model": "warehouse.PowerBackup",
                "title": "Power Backups",
                "url": "warehouse:power_backup_list",
            },
            {
                "model": "warehouse.ForkliftTruck",
                "title": "Forklift Trucks",
                "url": "warehouse:forklift_truck_list",
            },
        ],
    },
    {
        "slug": "inventory",
        "title": "Inventory",
        "icon": "📦",
        "entities": [
            {
                "model": "inventory.Product",
                "title": "Products",
                "url": "inventory:product_list",
            },
            {
                "model": "inventory.ProductBatch",
                "title": "Product Batches",
                "url": "inventory:product_batch_list",
            },
            {
                "model": "inventory.SerialUnit",
                "title": "Serial Units",
                "url": "inventory:serial_unit_list",
            },
            {
                "model": "inventory.StockLevel",
                "title": "Stock Levels",
                "url": "inventory:stock_level_list",
            },
            {
                "model": "inventory.ReorderRule",
                "title": "Reorder Rules",
                "url": "inventory:reorder_rule_list",
            },
            {
                "model": "inventory.ExpiryAlert",
                "title": "Expiry Alerts",
                "url": "inventory:expiry_alert_list",
            },
            {
                "model": "inventory.RecallNotice",
                "title": "Recall Notices",
                "url": "inventory:recall_notice_list",
            },
            {
                "model": "inventory.PackagingType",
                "title": "Packaging Types",
                "url": "inventory:packaging_type_list",
            },
            {
                "model": "inventory.UnitConversion",
                "title": "Unit Conversions",
                "url": "inventory:unit_conversion_list",
            },
            {
                "model": "inventory.StockAdjustment",
                "title": "Stock Adjustments",
                "url": "inventory:stock_adjustment_list",
            },
            {
                "model": "inventory.DisposalRecord",
                "title": "Disposal Records",
                "url": "inventory:disposal_record_list",
            },
            {
                "model": "inventory.QuarantineHold",
                "title": "Quarantine Holds",
                "url": "inventory:quarantine_hold_list",
            },
        ],
    },
    {
        "slug": "shipments",
        "title": "Shipments",
        "icon": "🛫",
        "entities": [
            {
                "model": "shipments.Shipment",
                "title": "Shipments",
                "url": "shipments:shipment_list",
            },
            {
                "model": "shipments.ShipmentLeg",
                "title": "Shipment Legs",
                "url": "shipments:shipment_leg_list",
            },
            {
                "model": "shipments.Consignment",
                "title": "Consignments",
                "url": "shipments:consignment_list",
            },
            {
                "model": "shipments.PickupRequest",
                "title": "Pickup Requests",
                "url": "shipments:pickup_request_list",
            },
            {
                "model": "shipments.DeliveryProof",
                "title": "Delivery Proofs",
                "url": "shipments:delivery_proof_list",
            },
            {
                "model": "shipments.ShipmentException",
                "title": "Shipment Exceptions",
                "url": "shipments:shipment_exception_list",
            },
            {
                "model": "shipments.CustomsDeclaration",
                "title": "Customs Declarations",
                "url": "shipments:customs_declaration_list",
            },
            {
                "model": "shipments.AirWaybill",
                "title": "Air Waybills",
                "url": "shipments:air_waybill_list",
            },
            {
                "model": "shipments.ContainerBooking",
                "title": "Container Bookings",
                "url": "shipments:container_booking_list",
            },
            {
                "model": "shipments.PackingList",
                "title": "Packing Lists",
                "url": "shipments:packing_list_list",
            },
            {
                "model": "shipments.FreightQuote",
                "title": "Freight Quotes",
                "url": "shipments:freight_quote_list",
            },
            {
                "model": "shipments.ReturnShipment",
                "title": "Return Shipments",
                "url": "shipments:return_shipment_list",
            },
        ],
    },
    {
        "slug": "routes",
        "title": "Routes",
        "icon": "🗺️",
        "entities": [
            {
                "model": "routes.Route",
                "title": "Routes",
                "url": "routes:route_list",
            },
            {
                "model": "routes.RouteStop",
                "title": "Route Stops",
                "url": "routes:route_stop_list",
            },
            {
                "model": "routes.Geofence",
                "title": "Geofences",
                "url": "routes:geofence_list",
            },
            {
                "model": "routes.DeliveryWindow",
                "title": "Delivery Windows",
                "url": "routes:delivery_window_list",
            },
            {
                "model": "routes.TripPlan",
                "title": "Trip Plans",
                "url": "routes:trip_plan_list",
            },
            {
                "model": "routes.TripCheckpoint",
                "title": "Trip Checkpoints",
                "url": "routes:trip_checkpoint_list",
            },
            {
                "model": "routes.RouteRisk",
                "title": "Route Risks",
                "url": "routes:route_risk_list",
            },
            {
                "model": "routes.TollEstimate",
                "title": "Toll Estimates",
                "url": "routes:toll_estimate_list",
            },
            {
                "model": "routes.TrafficAdvisory",
                "title": "Traffic Advisories",
                "url": "routes:traffic_advisory_list",
            },
            {
                "model": "routes.RestHalt",
                "title": "Rest Halts",
                "url": "routes:rest_halt_list",
            },
            {
                "model": "routes.FuelStation",
                "title": "Fuel Stations",
                "url": "routes:fuel_station_list",
            },
            {
                "model": "routes.RouteOptimisation",
                "title": "Route Optimisations",
                "url": "routes:route_optimisation_list",
            },
        ],
    },
    {
        "slug": "monitoring",
        "title": "Temperature Monitoring",
        "icon": "🌡️",
        "entities": [
            {
                "model": "monitoring.TemperatureSensor",
                "title": "Temperature Sensors",
                "url": "monitoring:temperature_sensor_list",
            },
            {
                "model": "monitoring.HumiditySensor",
                "title": "Humidity Sensors",
                "url": "monitoring:humidity_sensor_list",
            },
            {
                "model": "monitoring.SensorReading",
                "title": "Sensor Readings",
                "url": "monitoring:sensor_reading_list",
            },
            {
                "model": "monitoring.TemperatureProfile",
                "title": "Temperature Profiles",
                "url": "monitoring:temperature_profile_list",
            },
            {
                "model": "monitoring.ExcursionAlert",
                "title": "Excursion Alerts",
                "url": "monitoring:excursion_alert_list",
            },
            {
                "model": "monitoring.DataLogger",
                "title": "Data Loggers",
                "url": "monitoring:data_logger_list",
            },
            {
                "model": "monitoring.GatewayDevice",
                "title": "Gateway Devices",
                "url": "monitoring:gateway_device_list",
            },
            {
                "model": "monitoring.CalibrationCertificate",
                "title": "Calibration Certificates",
                "url": "monitoring:calibration_certificate_list",
            },
            {
                "model": "monitoring.AlertRule",
                "title": "Alert Rules",
                "url": "monitoring:alert_rule_list",
            },
            {
                "model": "monitoring.DoorOpenEvent",
                "title": "Door Open Events",
                "url": "monitoring:door_open_event_list",
            },
            {
                "model": "monitoring.ThermalMapping",
                "title": "Thermal Mappings",
                "url": "monitoring:thermal_mapping_list",
            },
            {
                "model": "monitoring.MeanKineticReport",
                "title": "Mean Kinetic Reports",
                "url": "monitoring:mean_kinetic_report_list",
            },
        ],
    },
    {
        "slug": "maintenance",
        "title": "Maintenance",
        "icon": "🔧",
        "entities": [
            {
                "model": "maintenance.ServiceWorkshop",
                "title": "Service Workshops",
                "url": "maintenance:service_workshop_list",
            },
            {
                "model": "maintenance.WorkOrder",
                "title": "Work Orders",
                "url": "maintenance:work_order_list",
            },
            {
                "model": "maintenance.PreventiveSchedule",
                "title": "Preventive Schedules",
                "url": "maintenance:preventive_schedule_list",
            },
            {
                "model": "maintenance.BreakdownTicket",
                "title": "Breakdown Tickets",
                "url": "maintenance:breakdown_ticket_list",
            },
            {
                "model": "maintenance.SparePart",
                "title": "Spare Parts",
                "url": "maintenance:spare_part_list",
            },
            {
                "model": "maintenance.PartRequisition",
                "title": "Part Requisitions",
                "url": "maintenance:part_requisition_list",
            },
            {
                "model": "maintenance.CompressorService",
                "title": "Compressor Services",
                "url": "maintenance:compressor_service_list",
            },
            {
                "model": "maintenance.DefrostCycle",
                "title": "Defrost Cycles",
                "url": "maintenance:defrost_cycle_list",
            },
            {
                "model": "maintenance.WarrantyClaim",
                "title": "Warranty Claims",
                "url": "maintenance:warranty_claim_list",
            },
            {
                "model": "maintenance.TechnicianProfile",
                "title": "Technician Profiles",
                "url": "maintenance:technician_profile_list",
            },
            {
                "model": "maintenance.ToolKit",
                "title": "Tool Kits",
                "url": "maintenance:tool_kit_list",
            },
            {
                "model": "maintenance.DowntimeLog",
                "title": "Downtime Logs",
                "url": "maintenance:downtime_log_list",
            },
        ],
    },
    {
        "slug": "compliance",
        "title": "Compliance",
        "icon": "🛡️",
        "entities": [
            {
                "model": "compliance.RegulatoryStandard",
                "title": "Regulatory Standards",
                "url": "compliance:regulatory_standard_list",
            },
            {
                "model": "compliance.AuditPlan",
                "title": "Audit Plans",
                "url": "compliance:audit_plan_list",
            },
            {
                "model": "compliance.AuditFinding",
                "title": "Audit Findings",
                "url": "compliance:audit_finding_list",
            },
            {
                "model": "compliance.CorrectiveAction",
                "title": "Corrective Actions",
                "url": "compliance:corrective_action_list",
            },
            {
                "model": "compliance.StandardProcedure",
                "title": "Standard Procedures",
                "url": "compliance:standard_procedure_list",
            },
            {
                "model": "compliance.DeviationReport",
                "title": "Deviation Reports",
                "url": "compliance:deviation_report_list",
            },
            {
                "model": "compliance.ChangeControl",
                "title": "Change Controls",
                "url": "compliance:change_control_list",
            },
            {
                "model": "compliance.LicenceRecord",
                "title": "Licence Records",
                "url": "compliance:licence_record_list",
            },
            {
                "model": "compliance.TrainingAttestation",
                "title": "Training Attestations",
                "url": "compliance:training_attestation_list",
            },
            {
                "model": "compliance.RiskAssessment",
                "title": "Risk Assessments",
                "url": "compliance:risk_assessment_list",
            },
            {
                "model": "compliance.SanitationLog",
                "title": "Sanitation Logs",
                "url": "compliance:sanitation_log_list",
            },
            {
                "model": "compliance.PestControlVisit",
                "title": "Pest Control Visits",
                "url": "compliance:pest_control_visit_list",
            },
        ],
    },
    {
        "slug": "customers",
        "title": "Customers",
        "icon": "🤝",
        "entities": [
            {
                "model": "customers.Customer",
                "title": "Customers",
                "url": "customers:customer_list",
            },
            {
                "model": "customers.CustomerContact",
                "title": "Customer Contacts",
                "url": "customers:customer_contact_list",
            },
            {
                "model": "customers.DeliveryAddress",
                "title": "Delivery Addresses",
                "url": "customers:delivery_address_list",
            },
            {
                "model": "customers.ServiceAgreement",
                "title": "Service Agreements",
                "url": "customers:service_agreement_list",
            },
            {
                "model": "customers.RateCard",
                "title": "Rate Cards",
                "url": "customers:rate_card_list",
            },
            {
                "model": "customers.CustomerComplaint",
                "title": "Customer Complaints",
                "url": "customers:customer_complaint_list",
            },
            {
                "model": "customers.FeedbackSurvey",
                "title": "Feedback Surveys",
                "url": "customers:feedback_survey_list",
            },
            {
                "model": "customers.SupportTicket",
                "title": "Support Tickets",
                "url": "customers:support_ticket_list",
            },
            {
                "model": "customers.SalesLead",
                "title": "Sales Leads",
                "url": "customers:sales_lead_list",
            },
            {
                "model": "customers.Proposal",
                "title": "Proposals",
                "url": "customers:proposal_list",
            },
            {
                "model": "customers.OnboardingTask",
                "title": "Onboarding Tasks",
                "url": "customers:onboarding_task_list",
            },
            {
                "model": "customers.CustomerVisit",
                "title": "Customer Visits",
                "url": "customers:customer_visit_list",
            },
        ],
    },
    {
        "slug": "suppliers",
        "title": "Suppliers",
        "icon": "🏷️",
        "entities": [
            {
                "model": "suppliers.Supplier",
                "title": "Suppliers",
                "url": "suppliers:supplier_list",
            },
            {
                "model": "suppliers.SupplierContract",
                "title": "Supplier Contracts",
                "url": "suppliers:supplier_contract_list",
            },
            {
                "model": "suppliers.PurchaseRequest",
                "title": "Purchase Requests",
                "url": "suppliers:purchase_request_list",
            },
            {
                "model": "suppliers.PurchaseOrder",
                "title": "Purchase Orders",
                "url": "suppliers:purchase_order_list",
            },
            {
                "model": "suppliers.SupplierQuotation",
                "title": "Supplier Quotations",
                "url": "suppliers:supplier_quotation_list",
            },
            {
                "model": "suppliers.SupplierAudit",
                "title": "Supplier Audits",
                "url": "suppliers:supplier_audit_list",
            },
            {
                "model": "suppliers.DryIceOrder",
                "title": "Dry Ice Orders",
                "url": "suppliers:dry_ice_order_list",
            },
            {
                "model": "suppliers.CoolantStock",
                "title": "Coolant Stocks",
                "url": "suppliers:coolant_stock_list",
            },
            {
                "model": "suppliers.PackagingOrder",
                "title": "Packaging Orders",
                "url": "suppliers:packaging_order_list",
            },
            {
                "model": "suppliers.VendorInvoice",
                "title": "Vendor Invoices",
                "url": "suppliers:vendor_invoice_list",
            },
            {
                "model": "suppliers.SupplierScorecard",
                "title": "Supplier Scorecards",
                "url": "suppliers:supplier_scorecard_list",
            },
            {
                "model": "suppliers.SupplierIssue",
                "title": "Supplier Issues",
                "url": "suppliers:supplier_issue_list",
            },
        ],
    },
    {
        "slug": "workforce",
        "title": "Workforce",
        "icon": "👷",
        "entities": [
            {
                "model": "workforce.Employee",
                "title": "Employees",
                "url": "workforce:employee_list",
            },
            {
                "model": "workforce.DriverProfile",
                "title": "Driver Profiles",
                "url": "workforce:driver_profile_list",
            },
            {
                "model": "workforce.ShiftRoster",
                "title": "Shift Rosters",
                "url": "workforce:shift_roster_list",
            },
            {
                "model": "workforce.AttendanceEntry",
                "title": "Attendance Entries",
                "url": "workforce:attendance_entry_list",
            },
            {
                "model": "workforce.LeaveRequest",
                "title": "Leave Requests",
                "url": "workforce:leave_request_list",
            },
            {
                "model": "workforce.PayrollRun",
                "title": "Payroll Runs",
                "url": "workforce:payroll_run_list",
            },
            {
                "model": "workforce.SkillCertificate",
                "title": "Skill Certificates",
                "url": "workforce:skill_certificate_list",
            },
            {
                "model": "workforce.SafetyGear",
                "title": "Safety Gears",
                "url": "workforce:safety_gear_list",
            },
            {
                "model": "workforce.GearIssue",
                "title": "Gear Issues",
                "url": "workforce:gear_issue_list",
            },
            {
                "model": "workforce.PerformanceReview",
                "title": "Performance Reviews",
                "url": "workforce:performance_review_list",
            },
            {
                "model": "workforce.TrainingSession",
                "title": "Training Sessions",
                "url": "workforce:training_session_list",
            },
            {
                "model": "workforce.DutyHoursLog",
                "title": "Duty Hours Logs",
                "url": "workforce:duty_hours_log_list",
            },
        ],
    },
    {
        "slug": "billing",
        "title": "Billing",
        "icon": "💳",
        "entities": [
            {
                "model": "billing.Invoice",
                "title": "Invoices",
                "url": "billing:invoice_list",
            },
            {
                "model": "billing.PaymentReceipt",
                "title": "Payment Receipts",
                "url": "billing:payment_receipt_list",
            },
            {
                "model": "billing.CreditNote",
                "title": "Credit Notes",
                "url": "billing:credit_note_list",
            },
            {
                "model": "billing.ChargeCode",
                "title": "Charge Codes",
                "url": "billing:charge_code_list",
            },
            {
                "model": "billing.FreightCharge",
                "title": "Freight Charges",
                "url": "billing:freight_charge_list",
            },
            {
                "model": "billing.StorageCharge",
                "title": "Storage Charges",
                "url": "billing:storage_charge_list",
            },
            {
                "model": "billing.ExpenseClaim",
                "title": "Expense Claims",
                "url": "billing:expense_claim_list",
            },
            {
                "model": "billing.TaxRate",
                "title": "Tax Rates",
                "url": "billing:tax_rate_list",
            },
            {
                "model": "billing.PaymentTerm",
                "title": "Payment Terms",
                "url": "billing:payment_term_list",
            },
            {
                "model": "billing.DisputeCase",
                "title": "Dispute Cases",
                "url": "billing:dispute_case_list",
            },
            {
                "model": "billing.BudgetLine",
                "title": "Budget Lines",
                "url": "billing:budget_line_list",
            },
            {
                "model": "billing.CollectionFollowup",
                "title": "Collection Followups",
                "url": "billing:collection_followup_list",
            },
        ],
    },
    {
        "slug": "pharma",
        "title": "Pharma & Vaccines",
        "icon": "💉",
        "entities": [
            {
                "model": "pharma.VaccineLot",
                "title": "Vaccine Lots",
                "url": "pharma:vaccine_lot_list",
            },
            {
                "model": "pharma.VialMonitor",
                "title": "Vial Monitors",
                "url": "pharma:vial_monitor_list",
            },
            {
                "model": "pharma.ImmunisationCentre",
                "title": "Immunisation Centres",
                "url": "pharma:immunisation_centre_list",
            },
            {
                "model": "pharma.VaccineAllocation",
                "title": "Vaccine Allocations",
                "url": "pharma:vaccine_allocation_list",
            },
            {
                "model": "pharma.IceLinedRefrigerator",
                "title": "Ice Lined Refrigerators",
                "url": "pharma:ice_lined_refrigerator_list",
            },
            {
                "model": "pharma.VaccineCarrier",
                "title": "Vaccine Carriers",
                "url": "pharma:vaccine_carrier_list",
            },
            {
                "model": "pharma.WastageRecord",
                "title": "Wastage Records",
                "url": "pharma:wastage_record_list",
            },
            {
                "model": "pharma.VaccinationSession",
                "title": "Vaccination Sessions",
                "url": "pharma:vaccination_session_list",
            },
            {
                "model": "pharma.ClinicalTrialKit",
                "title": "Clinical Trial Kits",
                "url": "pharma:clinical_trial_kit_list",
            },
            {
                "model": "pharma.BloodUnitTransport",
                "title": "Blood Unit Transports",
                "url": "pharma:blood_unit_transport_list",
            },
            {
                "model": "pharma.AdverseEvent",
                "title": "Adverse Events",
                "url": "pharma:adverse_event_list",
            },
            {
                "model": "pharma.ColdBoxDispatch",
                "title": "Cold Box Dispatches",
                "url": "pharma:cold_box_dispatch_list",
            },
        ],
    },
    {
        "slug": "food",
        "title": "Food Safety",
        "icon": "🥗",
        "entities": [
            {
                "model": "food.FoodProducer",
                "title": "Food Producers",
                "url": "food:food_producer_list",
            },
            {
                "model": "food.HarvestLot",
                "title": "Harvest Lots",
                "url": "food:harvest_lot_list",
            },
            {
                "model": "food.PrecoolingRun",
                "title": "Precooling Runs",
                "url": "food:precooling_run_list",
            },
            {
                "model": "food.RipeningChamber",
                "title": "Ripening Chambers",
                "url": "food:ripening_chamber_list",
            },
            {
                "model": "food.DairyTankerLoad",
                "title": "Dairy Tanker Loads",
                "url": "food:dairy_tanker_load_list",
            },
            {
                "model": "food.SeafoodCatch",
                "title": "Seafood Catches",
                "url": "food:seafood_catch_list",
            },
            {
                "model": "food.MeatCarcassLot",
                "title": "Meat Carcass Lots",
                "url": "food:meat_carcass_lot_list",
            },
            {
                "model": "food.MicrobialTest",
                "title": "Microbial Tests",
                "url": "food:microbial_test_list",
            },
            {
                "model": "food.ShelfLifeStudy",
                "title": "Shelf Life Studies",
                "url": "food:shelf_life_study_list",
            },
            {
                "model": "food.AllergenDeclaration",
                "title": "Allergen Declarations",
                "url": "food:allergen_declaration_list",
            },
            {
                "model": "food.TraceabilityRecord",
                "title": "Traceability Records",
                "url": "food:traceability_record_list",
            },
            {
                "model": "food.FoodRecallDrill",
                "title": "Food Recall Drills",
                "url": "food:food_recall_drill_list",
            },
        ],
    },
    {
        "slug": "energy",
        "title": "Energy & Sustainability",
        "icon": "🌱",
        "entities": [
            {
                "model": "energy.EnergyMeter",
                "title": "Energy Meters",
                "url": "energy:energy_meter_list",
            },
            {
                "model": "energy.PowerReading",
                "title": "Power Readings",
                "url": "energy:power_reading_list",
            },
            {
                "model": "energy.SolarArray",
                "title": "Solar Arrays",
                "url": "energy:solar_array_list",
            },
            {
                "model": "energy.BatteryBank",
                "title": "Battery Banks",
                "url": "energy:battery_bank_list",
            },
            {
                "model": "energy.ThermalStorage",
                "title": "Thermal Storages",
                "url": "energy:thermal_storage_list",
            },
            {
                "model": "energy.CarbonEntry",
                "title": "Carbon Entries",
                "url": "energy:carbon_entry_list",
            },
            {
                "model": "energy.RefrigerantLog",
                "title": "Refrigerant Logs",
                "url": "energy:refrigerant_log_list",
            },
            {
                "model": "energy.ElectricVehicleCharge",
                "title": "Electric Vehicle Charges",
                "url": "energy:electric_vehicle_charge_list",
            },
            {
                "model": "energy.WaterUsage",
                "title": "Water Usages",
                "url": "energy:water_usage_list",
            },
            {
                "model": "energy.WasteManifest",
                "title": "Waste Manifests",
                "url": "energy:waste_manifest_list",
            },
            {
                "model": "energy.SustainabilityGoal",
                "title": "Sustainability Goals",
                "url": "energy:sustainability_goal_list",
            },
            {
                "model": "energy.UtilityBill",
                "title": "Utility Bills",
                "url": "energy:utility_bill_list",
            },
        ],
    },
    {
        "slug": "security",
        "title": "Security",
        "icon": "🔐",
        "entities": [
            {
                "model": "security.GuardPost",
                "title": "Guard Posts",
                "url": "security:guard_post_list",
            },
            {
                "model": "security.AccessCard",
                "title": "Access Cards",
                "url": "security:access_card_list",
            },
            {
                "model": "security.GateEntry",
                "title": "Gate Entries",
                "url": "security:gate_entry_list",
            },
            {
                "model": "security.CameraUnit",
                "title": "Camera Units",
                "url": "security:camera_unit_list",
            },
            {
                "model": "security.TamperSeal",
                "title": "Tamper Seals",
                "url": "security:tamper_seal_list",
            },
            {
                "model": "security.SecurityIncident",
                "title": "Security Incidents",
                "url": "security:security_incident_list",
            },
            {
                "model": "security.VisitorPass",
                "title": "Visitor Passes",
                "url": "security:visitor_pass_list",
            },
            {
                "model": "security.KeyRegister",
                "title": "Key Registers",
                "url": "security:key_register_list",
            },
            {
                "model": "security.FireExtinguisher",
                "title": "Fire Extinguishers",
                "url": "security:fire_extinguisher_list",
            },
            {
                "model": "security.FireDrill",
                "title": "Fire Drills",
                "url": "security:fire_drill_list",
            },
            {
                "model": "security.PatrolRound",
                "title": "Patrol Rounds",
                "url": "security:patrol_round_list",
            },
            {
                "model": "security.EmergencyContact",
                "title": "Emergency Contacts",
                "url": "security:emergency_contact_list",
            },
        ],
    },
    {
        "slug": "analytics",
        "title": "Analytics",
        "icon": "📊",
        "entities": [
            {
                "model": "analytics.KpiDefinition",
                "title": "Kpi Definitions",
                "url": "analytics:kpi_definition_list",
            },
            {
                "model": "analytics.KpiSnapshot",
                "title": "Kpi Snapshots",
                "url": "analytics:kpi_snapshot_list",
            },
            {
                "model": "analytics.ScheduledReport",
                "title": "Scheduled Reports",
                "url": "analytics:scheduled_report_list",
            },
            {
                "model": "analytics.DashboardWidget",
                "title": "Dashboard Widgets",
                "url": "analytics:dashboard_widget_list",
            },
            {
                "model": "analytics.DemandForecast",
                "title": "Demand Forecasts",
                "url": "analytics:demand_forecast_list",
            },
            {
                "model": "analytics.CapacityPlan",
                "title": "Capacity Plans",
                "url": "analytics:capacity_plan_list",
            },
            {
                "model": "analytics.CostAnalysis",
                "title": "Cost Analysises",
                "url": "analytics:cost_analysis_list",
            },
            {
                "model": "analytics.ServiceLevelReport",
                "title": "Service Level Reports",
                "url": "analytics:service_level_report_list",
            },
            {
                "model": "analytics.ModelRun",
                "title": "Model Runs",
                "url": "analytics:model_run_list",
            },
            {
                "model": "analytics.AnomalySignal",
                "title": "Anomaly Signals",
                "url": "analytics:anomaly_signal_list",
            },
            {
                "model": "analytics.BenchmarkEntry",
                "title": "Benchmark Entries",
                "url": "analytics:benchmark_entry_list",
            },
            {
                "model": "analytics.ExportJob",
                "title": "Export Jobs",
                "url": "analytics:export_job_list",
            },
        ],
    },
    {
        "slug": "documents",
        "title": "Documents",
        "icon": "📁",
        "entities": [
            {
                "model": "documents.DocumentFolder",
                "title": "Document Folders",
                "url": "documents:document_folder_list",
            },
            {
                "model": "documents.ContractFile",
                "title": "Contract Files",
                "url": "documents:contract_file_list",
            },
            {
                "model": "documents.ShippingLabel",
                "title": "Shipping Labels",
                "url": "documents:shipping_label_list",
            },
            {
                "model": "documents.Manifest",
                "title": "Manifests",
                "url": "documents:manifest_list",
            },
            {
                "model": "documents.CertificateOfAnalysis",
                "title": "Certificate Of Analysises",
                "url": "documents:certificate_of_analysis_list",
            },
            {
                "model": "documents.InsurancePolicy",
                "title": "Insurance Policies",
                "url": "documents:insurance_policy_list",
            },
            {
                "model": "documents.ImportLicence",
                "title": "Import Licences",
                "url": "documents:import_licence_list",
            },
            {
                "model": "documents.TemplateDocument",
                "title": "Template Documents",
                "url": "documents:template_document_list",
            },
            {
                "model": "documents.ArchiveBox",
                "title": "Archive Boxes",
                "url": "documents:archive_box_list",
            },
            {
                "model": "documents.SignatureRequest",
                "title": "Signature Requests",
                "url": "documents:signature_request_list",
            },
            {
                "model": "documents.PolicyAcknowledgement",
                "title": "Policy Acknowledgements",
                "url": "documents:policy_acknowledgement_list",
            },
            {
                "model": "documents.Attachment",
                "title": "Attachments",
                "url": "documents:attachment_list",
            },
        ],
    },
    {
        "slug": "notifications",
        "title": "Notifications",
        "icon": "🔔",
        "entities": [
            {
                "model": "notifications.NotificationChannel",
                "title": "Notification Channels",
                "url": "notifications:notification_channel_list",
            },
            {
                "model": "notifications.MessageTemplate",
                "title": "Message Templates",
                "url": "notifications:message_template_list",
            },
            {
                "model": "notifications.EmailDispatch",
                "title": "Email Dispatches",
                "url": "notifications:email_dispatch_list",
            },
            {
                "model": "notifications.SmsDispatch",
                "title": "Sms Dispatches",
                "url": "notifications:sms_dispatch_list",
            },
            {
                "model": "notifications.PushDispatch",
                "title": "Push Dispatches",
                "url": "notifications:push_dispatch_list",
            },
            {
                "model": "notifications.EscalationMatrix",
                "title": "Escalation Matrixes",
                "url": "notifications:escalation_matrix_list",
            },
            {
                "model": "notifications.SubscriptionPreference",
                "title": "Subscription Preferences",
                "url": "notifications:subscription_preference_list",
            },
            {
                "model": "notifications.BroadcastNotice",
                "title": "Broadcast Notices",
                "url": "notifications:broadcast_notice_list",
            },
            {
                "model": "notifications.OnCallSchedule",
                "title": "On Call Schedules",
                "url": "notifications:on_call_schedule_list",
            },
            {
                "model": "notifications.ReminderTask",
                "title": "Reminder Tasks",
                "url": "notifications:reminder_task_list",
            },
            {
                "model": "notifications.WebhookEndpoint",
                "title": "Webhook Endpoints",
                "url": "notifications:webhook_endpoint_list",
            },
            {
                "model": "notifications.DeliveryFailure",
                "title": "Delivery Failures",
                "url": "notifications:delivery_failure_list",
            },
        ],
    },
    {
        "slug": "administration",
        "title": "Administration",
        "icon": "⚙️",
        "entities": [
            {
                "model": "administration.Branch",
                "title": "Branches",
                "url": "administration:branch_list",
            },
            {
                "model": "administration.Department",
                "title": "Departments",
                "url": "administration:department_list",
            },
            {
                "model": "administration.JobRole",
                "title": "Job Roles",
                "url": "administration:job_role_list",
            },
            {
                "model": "administration.HolidayCalendar",
                "title": "Holiday Calendars",
                "url": "administration:holiday_calendar_list",
            },
            {
                "model": "administration.SystemSetting",
                "title": "System Settings",
                "url": "administration:system_setting_list",
            },
            {
                "model": "administration.NumberSequence",
                "title": "Number Sequences",
                "url": "administration:number_sequence_list",
            },
            {
                "model": "administration.ApprovalWorkflow",
                "title": "Approval Workflows",
                "url": "administration:approval_workflow_list",
            },
            {
                "model": "administration.ApiClient",
                "title": "Api Clients",
                "url": "administration:api_client_list",
            },
            {
                "model": "administration.DataImport",
                "title": "Data Imports",
                "url": "administration:data_import_list",
            },
            {
                "model": "administration.BackupRecord",
                "title": "Backup Records",
                "url": "administration:backup_record_list",
            },
            {
                "model": "administration.ReleaseNote",
                "title": "Release Notes",
                "url": "administration:release_note_list",
            },
            {
                "model": "administration.FeedbackIdea",
                "title": "Feedback Ideas",
                "url": "administration:feedback_idea_list",
            },
        ],
    },
]
